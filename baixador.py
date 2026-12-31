"""Woni - baixador de vídeos (yt-dlp + ffmpeg) numa janela nativa.

Uso:
    python baixador.py              abre a janela (pywebview)
    python baixador.py --server     só o servidor, em http://127.0.0.1:8765 (teste no navegador)
    python baixador.py --server --port 9000
"""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import cortador

APP_NOME = "Woni"
APP_VERSAO = "2.7"
CONGELADO = getattr(sys, "frozen", False)
try:
    from build_info import BUILD  # escrito pelo GitHub Actions (número do build)
except ImportError:
    BUILD = 0
WINDOWS = os.name == "nt"

# Pasta do .exe (ou do script). Quando congelado, ffmpeg.exe/ffprobe.exe ficam ao lado do .exe.
if CONGELADO:
    PASTA_APP = os.path.dirname(sys.executable)
    PASTA_RECURSOS = sys._MEIPASS
    os.environ["PATH"] = PASTA_APP + os.pathsep + os.environ.get("PATH", "")
else:
    PASTA_APP = os.path.dirname(os.path.abspath(__file__))
    PASTA_RECURSOS = PASTA_APP

# Pasta de dados do usuário (yt-dlp atualizado fica aqui).
if WINDOWS:
    _BASE_DADOS = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
else:
    _BASE_DADOS = os.path.join(os.path.expanduser("~"), ".local", "share")
PASTA_DADOS = os.path.join(_BASE_DADOS, "Woni")
# Até a 1.7 a pasta se chamava SharkDownloader: muda de nome uma vez, levando histórico e ajustes. Se não der (outro programa usando um arquivo dela), continua usando a pasta antiga.
_PASTA_ANTIGA = os.path.join(_BASE_DADOS, "SharkDownloader")
if not os.path.isdir(PASTA_DADOS) and os.path.isdir(_PASTA_ANTIGA):
    try:
        os.rename(_PASTA_ANTIGA, PASTA_DADOS)
    except OSError:
        PASTA_DADOS = _PASTA_ANTIGA
YTDLP_ATUALIZADO = os.path.join(PASTA_DADOS, "yt-dlp.zip")
HISTORICO = os.path.join(PASTA_DADOS, "historico.json")

# yt-dlp atualizado pelo botão "atualizar" (zipapp oficial) tem prioridade sobre o embutido no .exe.
if os.path.isfile(YTDLP_ATUALIZADO) and "--sem-atualizacao" not in sys.argv:
    sys.path.insert(0, YTDLP_ATUALIZADO)
try:
    import yt_dlp
    from yt_dlp.postprocessor.common import PostProcessor
except Exception:
    if sys.path and sys.path[0] == YTDLP_ATUALIZADO:
        sys.path.pop(0)
        for nome in [m for m in sys.modules if m == "yt_dlp" or m.startswith("yt_dlp.")]:
            del sys.modules[nome]
        import yt_dlp
        from yt_dlp.postprocessor.common import PostProcessor
    else:
        raise

# O FormatSorter do yt-dlp guarda os limites do format_sort num dicionário da CLASSE. Num programa que fica
# aberto (e baixa vários ao mesmo tempo) um download herdava o "res:360" ou o codec do anterior.
# Cada ordenação passa a ter sua própria cópia.
try:
    from yt_dlp.utils import FormatSorter as _FormatSorter
    _format_sorter_init = _FormatSorter.__init__

    def _format_sorter_isolado(self, *args, **kwargs):
        self.settings = copy.deepcopy(type(self).settings)
        _format_sorter_init(self, *args, **kwargs)

    _FormatSorter.__init__ = _format_sorter_isolado
except (ImportError, AttributeError):
    pass

YTDLP_VERSAO = yt_dlp.version.__version__
YTDLP_ORIGEM = "atualizado" if getattr(yt_dlp, "__file__", "").startswith(YTDLP_ATUALIZADO) else "embutido"

# Nenhum subprocesso (ffmpeg/ffprobe, inclusive os que o yt-dlp abre) pode piscar janela preta.
CREATE_NO_WINDOW = 0x08000000
if WINDOWS:
    _popen_init = subprocess.Popen.__init__

    def _popen_sem_janela(self, *args, **kwargs):
        kwargs["creationflags"] = kwargs.get("creationflags", 0) | CREATE_NO_WINDOW
        _popen_init(self, *args, **kwargs)

    subprocess.Popen.__init__ = _popen_sem_janela


def rodar(cmd):
    """Roda ffmpeg/ffprobe sem janela; devolve (código, saída, erro)."""
    flags = CREATE_NO_WINDOW if WINDOWS else 0
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=flags)
    return p.returncode, p.stdout, p.stderr


# ---------------------------------------------------------------- opções do yt-dlp

ALTURAS = {"max": None, "8k": 4320, "4k": 2160, "1440": 1440, "1080": 1080, "720": 720,
           "480": 480, "360": 360, "240": 240, "144": 144}
CODECS = {"h264": "vcodec:h264", "av1": "vcodec:av01", "vp9": "vcodec:vp9"}
AJUSTES_PADRAO = {
    "qualidade": "1080", "codec": "h264", "formato": "auto",
    "audioFormato": "mp3", "bitrate": "320",
    "pasta": "", "playlist": False, "cookies": "", "simultaneos": 3,
    "capaAudio": True, "limite": "0", "playlistMax": "0",
}
FORMATOS_CAPA = {"mp3", "m4a", "opus", "ogg", "melhor"}  # wav não aceita capa


NAVEGADORES = {"chrome", "edge", "firefox", "brave", "opera"}
MODELO_NOME = "%(title).150B [%(id)s].%(ext)s"


def pasta_padrao():
    return os.path.join(os.path.expanduser("~"), "Downloads", "Baixador")


def montar_opcoes(modo, aj):
    """Traduz modo + ajustes da interface em opções do yt-dlp."""
    pasta = os.path.expanduser(aj.get("pasta") or "") or pasta_padrao()
    sufixo = ""
    if modo == "mudo":
        # Nome próprio para não sobrescrever (nem ser confundido com) a versão normal.
        sufixo += " (mudo)"
    modelo = f"%(title).150B{sufixo} [%(id)s].%(ext)s"
    opcoes = {
        "outtmpl": os.path.join(pasta, modelo),
        "windowsfilenames": True,
        "noplaylist": not aj.get("playlist"),
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "postprocessors": [],
        # Vídeos em pedaços (HLS/DASH: Twitter, Instagram, lives...) baixam 4 pedaços de uma vez.
        "concurrent_fragment_downloads": 4,
        # O YouTube exige um runtime de JavaScript: usa o primeiro que achar (deno.exe ao lado do .exe, ou instalado).
        "js_runtimes": {"deno": {}, "node": {}, "bun": {}, "quickjs": {}},
    }
    if aj.get("cookies") in NAVEGADORES:
        opcoes["cookiesfrombrowser"] = (aj["cookies"],)
    limite = int(aj.get("limite") or 0)  # KB/s por download
    if limite > 0:
        opcoes["ratelimit"] = limite * 1024
    maximo = int(aj.get("playlistMax") or 0)
    if maximo > 0:
        opcoes["playlistend"] = maximo

    formato = aj.get("formato", "auto")
    codec = aj.get("codec", "h264")
    if formato == "webm" and codec == "h264":
        codec = "vp9"  # webm não aceita h264

    if modo in ("auto", "mudo"):
        ordem = []
        altura = ALTURAS.get(aj.get("qualidade", "1080"), 1080)
        if altura:
            ordem.append(f"res:{altura}")
        ordem.append(CODECS.get(codec, "vcodec:h264"))
        if codec == "h264":
            ordem.append("acodec:aac")
        opcoes["format_sort"] = ordem

    if modo == "auto":
        opcoes["format"] = "bv*+ba/b"
        if formato == "auto":
            opcoes["merge_output_format"] = "mp4/mkv"
        else:
            opcoes["merge_output_format"] = formato
            opcoes["postprocessors"].append({"key": "FFmpegVideoRemuxer", "preferedformat": formato})
    elif modo == "audio":
        opcoes["format"] = "ba/b"
        af = aj.get("audioFormato", "mp3")
        opcoes["postprocessors"].append({
            "key": "FFmpegExtractAudio",
            "preferredcodec": {"melhor": "best", "ogg": "vorbis"}.get(af, af),
            "preferredquality": str(aj.get("bitrate", "320")).rstrip("k"),
        })
    elif modo == "mudo":
        opcoes["format"] = "bv*/b"
    else:
        raise ValueError("modo inválido")

    escolhido = aj.get("formatoEscolhido")  # qualidade escolhida na lista do link (só para aquele download)
    if escolhido:
        opcoes["format"] = escolhido + ("" if modo == "audio" else "/" + opcoes["format"])

    if modo == "audio" and aj.get("capaAudio", True):
        opcoes["postprocessors"].append({"key": "FFmpegMetadata", "add_metadata": True, "add_chapters": False})
        if aj.get("audioFormato", "mp3") in FORMATOS_CAPA:
            opcoes["writethumbnail"] = True
            opcoes["outtmpl"] = {"default": opcoes["outtmpl"], "pl_thumbnail": ""}
            opcoes["postprocessors"].append({"key": "EmbedThumbnail", "already_have_thumbnail": False})
    return opcoes, pasta, formato


class Finalizar(PostProcessor):
    """Roda depois de o arquivo chegar na pasta: tira o áudio (mudo) e registra o arquivo."""

    def __init__(self, tarefa, modo, formato):
        super().__init__(None)
        self.tarefa, self.modo, self.formato = tarefa, modo, formato

    def run(self, info):
        caminho = info.get("filepath") or info.get("_filename")
        if not caminho or not os.path.exists(caminho):
            return [], info
        self.tarefa.update(estado="processando", eta=None, velocidade=None)

        if self.modo == "mudo":
            base, ext = os.path.splitext(caminho)
            if self.formato in ("mp4", "webm", "mkv"):
                ext = "." + self.formato
            temp = base + ".sem-audio" + ext
            cod, _, err = rodar(["ffmpeg", "-y", "-v", "error", "-i", caminho, "-map", "0:v", "-c", "copy", "-an", temp])
            if cod != 0:
                raise yt_dlp.utils.PostProcessingError("ffmpeg (mudo): " + err.strip()[-300:])
            if os.path.abspath(caminho) != os.path.abspath(base + ext):
                os.remove(caminho)
            os.replace(temp, base + ext)
            caminho = base + ext


        info["filepath"] = caminho
        self.tarefa.arquivos.append(caminho)
        return [], info


# ---------------------------------------------------------------- tarefas

ATIVOS = ("fila", "baixando", "processando")
FINAIS = ("ok", "erro", "parado")


class Tarefa:
    def __init__(self, url, modo, ajustes=None):
        self.id = uuid.uuid4().hex[:10]
        self.url, self.modo = url, modo
        self.ajustes = ajustes or {}
        self.titulo = url
        self.estado = "fila"  # fila | baixando | processando | ok | erro | parado
        self.porcentagem = 0.0
        self.velocidade = None
        self.eta = None
        self.parte = ""
        self.erro = None
        self.detalhe = None
        self.arquivos = []
        self.pasta = None
        self.tamanho = None
        self.miniatura = None
        self.criado = time.time()
        self.parar = False
        self.trava = threading.Lock()

    def update(self, **campos):
        with self.trava:
            for k, v in campos.items():
                setattr(self, k, v)

    def json(self):
        with self.trava:
            return {
                "id": self.id, "url": self.url, "modo": self.modo, "titulo": self.titulo,
                "estado": self.estado, "porcentagem": round(self.porcentagem, 1),
                "velocidade": self.velocidade, "eta": self.eta, "parte": self.parte,
                "erro": self.erro, "detalhe": self.detalhe,
                "arquivos": [os.path.basename(a) for a in self.arquivos],
                "tamanho": self.tamanho, "criado": self.criado, "pasta": self.pasta,
                "miniatura": self.miniatura,
            }

    def salvar(self):
        """O que vai para o histórico em disco."""
        with self.trava:
            return {"id": self.id, "url": self.url, "modo": self.modo, "ajustes": self.ajustes,
                    "titulo": self.titulo, "estado": self.estado, "erro": self.erro, "detalhe": self.detalhe,
                    "arquivos": self.arquivos, "pasta": self.pasta, "tamanho": self.tamanho,
                    "criado": self.criado, "porcentagem": self.porcentagem, "miniatura": self.miniatura}

    @classmethod
    def carregar(cls, d):
        t = cls(d["url"], d.get("modo", "auto"), d.get("ajustes"))
        for k in ("id", "titulo", "estado", "erro", "detalhe", "arquivos", "pasta", "tamanho", "criado", "porcentagem",
                  "miniatura"):
            if d.get(k) is not None:
                setattr(t, k, d[k])
        if t.estado in ATIVOS:  # o programa fechou no meio do download
            t.estado, t.erro = "parado", None
        return t


TAREFAS = {}
ORDEM = []
TRAVA_LISTA = threading.RLock()


class Vagas:
    """Limita quantos downloads rodam juntos; o limite muda pelos ajustes."""

    def __init__(self, limite):
        self.limite, self.ativos = limite, 0
        self.cond = threading.Condition()

    def ajustar(self, limite):
        with self.cond:
            self.limite = max(1, min(5, int(limite)))
            self.cond.notify_all()

    def __enter__(self):
        with self.cond:
            while self.ativos >= self.limite:
                self.cond.wait()
            self.ativos += 1

    def __exit__(self, *exc):
        with self.cond:
            self.ativos -= 1
            self.cond.notify_all()


VAGAS = Vagas(3)


def salvar_historico():
    with TRAVA_LISTA:
        dados = [TAREFAS[i].salvar() for i in ORDEM][:500]
        try:
            os.makedirs(PASTA_DADOS, exist_ok=True)
            temp = HISTORICO + ".tmp"
            with open(temp, "w", encoding="utf-8") as f:
                json.dump(dados, f, ensure_ascii=False)
            os.replace(temp, HISTORICO)
        except OSError:
            pass


def carregar_historico():
    try:
        with open(HISTORICO, encoding="utf-8") as f:
            dados = json.load(f)
    except (OSError, ValueError):
        return
    for d in dados:
        try:
            t = Tarefa.carregar(d)
        except (KeyError, TypeError):
            continue
        TAREFAS[t.id] = t
        ORDEM.append(t.id)


def limpar_erro(msg):
    msg = str(msg)
    for prefixo in ("ERROR: ", "\x1b[0;31mERROR:\x1b[0m "):
        if msg.startswith(prefixo):
            msg = msg[len(prefixo):]
    return msg.strip()


# Erros comuns do yt-dlp explicados em português. A mensagem original fica no "detalhe".
EXPLICACOES = [
    (("ffmpeg not found", "ffprobe not found", "ffmpeg is not installed", "ffprobe and ffmpeg"),
     "Faltou o ffmpeg.exe ou o ffprobe.exe ao lado do Woni.exe."),
    (("private video", "video is private", "this post is private"),
     "Vídeo privado. Entre na conta no navegador e escolha esse navegador em Ajustes > Outros > Cookies."),
    (("confirm your age", "age-restricted", "age restricted", "inappropriate for some users"),
     "Vídeo com restrição de idade. Entre na conta no navegador e escolha esse navegador em Ajustes > Outros > Cookies."),
    (("not a bot",),
     "O YouTube pediu para confirmar que você não é um robô. Tente de novo mais tarde, use os cookies do navegador "
     "(Ajustes > Outros) ou atualize o yt-dlp."),
    (("could not copy", "failed to decrypt", "cookie database", "dpapi", "app-bound"),
     "Não deu para ler os cookies desse navegador. Feche-o totalmente e tente de novo; se for Chrome ou Edge, "
     "use o Firefox, porque eles protegem os cookies."),
    (("login required", "requires authentication", "log in", "login to view", "sign in to"),
     "Esse conteúdo pede login. Entre na conta no navegador e escolha esse navegador em Ajustes > Outros > Cookies."),
    (("unsupported url",), "Esse link não é de um site suportado, ou não aponta para um vídeo."),
    (("not available in your country", "geo restrict", "geo-restrict", "blocked it in your country"),
     "Esse vídeo está bloqueado na sua região."),
    (("video unavailable", "is unavailable", "has been removed", "no longer available", "does not exist",
      "http error 404", "not found"),
     "Vídeo indisponível: foi removido, o link está errado ou a conta é privada."),
    (("there's no video", "no video could be found", "no video formats", "no media found"),
     "Não há vídeo nesse link."),
    (("http error 429", "too many requests", "rate-limit", "rate limit"),
     "O site limitou os downloads por excesso de pedidos. Espere alguns minutos e tente de novo."),
    (("requested format is not available",),
     "Essa qualidade ou formato não existe para esse vídeo. Tente \"máx\" ou outro codec em Ajustes."),
    (("getaddrinfo", "failed to resolve", "name or service not known", "timed out", "connection reset",
      "network is unreachable", "no route to host", "connection refused", "unable to connect"),
     "Sem conexão com o site. Confira a internet e tente de novo."),
    (("http error 403", "forbidden"),
     "O site recusou o download. Clique em \"Atualizar yt-dlp\" em Ajustes e reabra o programa."),
    (("unable to extract", "unable to download", "nsig extraction", "signature extraction"),
     "O site mudou e o yt-dlp não conseguiu ler a página. Clique em \"Atualizar yt-dlp\" em Ajustes e reabra o programa."),
    (("no space left", "disk full", "errno 28"), "O disco está cheio."),
    (("permission denied", "errno 13", "access is denied"),
     "Sem permissão para salvar na pasta de destino. Escolha outra pasta em Ajustes > Outros."),
]


def explicar(msg):
    baixo = msg.lower()
    for chaves, texto in EXPLICACOES:
        if any(c in baixo for c in chaves):
            return texto
    return msg


def falhou(tarefa, msg):
    msg = limpar_erro(msg)
    texto = explicar(msg)
    tarefa.update(estado="erro", erro=texto, detalhe=msg if texto != msg else None, velocidade=None, eta=None)


def miniatura_de(info):
    """Uma miniatura pequena (as maiores do YouTube passam de 1 MB)."""
    thumbs = [t for t in (info.get("thumbnails") or []) if t.get("url", "").startswith("http")]
    pequenas = [t for t in thumbs if t.get("width") and t["width"] <= 400]
    if pequenas:
        return max(pequenas, key=lambda t: t["width"])["url"]
    t = info.get("thumbnail")
    return t if t and t.startswith("http") else None


def baixar(tarefa):
    try:
        _baixar(tarefa)
    finally:
        salvar_historico()
        avisar_fim(tarefa)


def _baixar(tarefa):
    with VAGAS:
        if tarefa.parar:
            return tarefa.update(estado="parado")
        try:
            aj = dict(AJUSTES_PADRAO, **(tarefa.ajustes or {}))
            opcoes, pasta, formato = montar_opcoes(tarefa.modo, aj)
            os.makedirs(pasta, exist_ok=True)

            tarefa.update(pasta=pasta)

            def progresso(d):
                if tarefa.parar:
                    raise yt_dlp.utils.DownloadCancelled("parado")
                info = d.get("info_dict") or {}
                campos = {"titulo": info.get("title") or tarefa.titulo}
                if not tarefa.miniatura and miniatura_de(info):
                    campos["miniatura"] = miniatura_de(info)
                if d["status"] == "downloading":
                    total = d.get("total_bytes") or d.get("total_bytes_estimate")
                    baixado = d.get("downloaded_bytes") or 0
                    if total:
                        campos["tamanho"] = total
                        campos["porcentagem"] = min(100.0, baixado * 100 / total)
                    elif d.get("fragment_count"):
                        campos["porcentagem"] = (d.get("fragment_index") or 0) * 100 / d["fragment_count"]
                    campos.update(estado="baixando", velocidade=d.get("speed"), eta=d.get("eta"))
                    tem_v = info.get("vcodec") not in (None, "none")
                    tem_a = info.get("acodec") not in (None, "none")
                    parte = "vídeo" if tem_v and not tem_a else "áudio" if tem_a and not tem_v else ""
                    indice, total_lista = info.get("playlist_index"), info.get("n_entries") or info.get("playlist_count")
                    if indice and total_lista and total_lista > 1:
                        parte = f"{indice} de {total_lista}" + (f" · {parte}" if parte else "")
                    campos["parte"] = parte
                elif d["status"] == "finished":
                    campos["porcentagem"] = 100.0
                tarefa.update(**campos)

            def pos_processo(d):
                if d["status"] == "started":
                    tarefa.update(estado="processando", eta=None, velocidade=None, parte="")

            opcoes["progress_hooks"] = [progresso]
            opcoes["postprocessor_hooks"] = [pos_processo]
            # Link já lido quando foi colado: baixa direto, sem ler a página de novo.
            pronto = link_pronto(tarefa.url, aj) if opcoes.get("noplaylist") else None
            if tarefa.parar:
                return tarefa.update(estado="parado")
            if pronto:
                campos = {"titulo": pronto.info.get("title") or tarefa.titulo}
                if not tarefa.miniatura and miniatura_de(pronto.info):
                    campos["miniatura"] = miniatura_de(pronto.info)
                tarefa.update(**campos)
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.add_post_processor(Finalizar(tarefa, tarefa.modo, formato), when="after_move")
                if pronto:
                    # Se os endereços tiverem expirado, o próprio yt-dlp lê o link de novo e baixa.
                    cod = ydl.download_with_info_file(pronto.arquivo)
                else:
                    cod = ydl.download([tarefa.url])
            if tarefa.arquivos:
                total = sum(os.path.getsize(a) for a in tarefa.arquivos if os.path.exists(a))
                tarefa.update(estado="ok", porcentagem=100.0, tamanho=total or tarefa.tamanho)
            else:
                falhou(tarefa, "Nenhum arquivo foi salvo." if cod == 0 else "Falha no download.")
        except yt_dlp.utils.DownloadCancelled:
            tarefa.update(estado="parado", velocidade=None, eta=None)
        except yt_dlp.utils.DownloadError as e:
            if tarefa.parar:
                return tarefa.update(estado="parado", velocidade=None, eta=None)
            falhou(tarefa, e.msg if hasattr(e, "msg") else e)
        except Exception as e:  # noqa: BLE001 - qualquer falha vira mensagem na lista
            falhou(tarefa, str(e) or e.__class__.__name__)


def nova_tarefa(url, modo, ajustes):
    tarefa = Tarefa(url, modo, ajustes)
    with TRAVA_LISTA:
        TAREFAS[tarefa.id] = tarefa
        ORDEM.insert(0, tarefa.id)
    threading.Thread(target=baixar, args=(tarefa,), daemon=True).start()
    return tarefa


def repetir(tarefa):
    """Tenta de novo um download que deu erro ou foi parado (o yt-dlp continua de onde parou)."""
    if tarefa.modo not in ("auto", "audio", "mudo"):  # GIF saiu do app: tenta de novo como vídeo
        tarefa.modo = "auto"
    for k in ("corte", "legendas", "legendasIdioma", "legendasAuto"):
        (tarefa.ajustes or {}).pop(k, None)
    tarefa.update(estado="fila", erro=None, detalhe=None, parar=False, porcentagem=0.0,
                  velocidade=None, eta=None, parte="", arquivos=[])
    threading.Thread(target=baixar, args=(tarefa,), daemon=True).start()


# ---------------------------------------------------------------- utilidades da interface

def abrir_pasta(pasta):
    pasta = os.path.expanduser(pasta or "") or pasta_padrao()
    os.makedirs(pasta, exist_ok=True)
    if WINDOWS:
        os.startfile(pasta)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", pasta])
    else:
        subprocess.Popen(["xdg-open", pasta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return pasta


def mostrar_arquivo(caminho):
    """Abre o Explorer com o arquivo já selecionado."""
    if not os.path.exists(caminho):
        return abrir_pasta(os.path.dirname(caminho))
    if WINDOWS:
        subprocess.Popen(f'explorer /select,"{os.path.normpath(caminho)}"')
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", caminho])
    else:
        subprocess.Popen(["xdg-open", os.path.dirname(caminho)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return caminho


def ler_area_transferencia():
    """Plano B para o botão "colar" quando o navegador não libera navigator.clipboard."""
    if WINDOWS:
        import ctypes
        from ctypes import wintypes
        u32, k32 = ctypes.windll.user32, ctypes.windll.kernel32
        u32.GetClipboardData.restype = wintypes.HANDLE
        k32.GlobalLock.restype = wintypes.LPVOID
        k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
        k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
        if not u32.OpenClipboard(None):
            return ""
        try:
            h = u32.GetClipboardData(13)  # CF_UNICODETEXT
            if not h:
                return ""
            p = k32.GlobalLock(h)
            try:
                return ctypes.wstring_at(p) if p else ""
            finally:
                k32.GlobalUnlock(h)
        finally:
            u32.CloseClipboard()
    for cmd in (["wl-paste", "-n"], ["xclip", "-o", "-selection", "clipboard"], ["pbpaste"]):
        if shutil.which(cmd[0]):
            return subprocess.run(cmd, capture_output=True, text=True).stdout
    return ""


def versao_tupla(v):
    return tuple(int(x) for x in v.split(".") if x.isdigit())


URL_YTDLP = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp"
URL_YTDLP_ULTIMA = "https://github.com/yt-dlp/yt-dlp/releases/latest"
_VERIFICACAO = {}


class _SemRedirecionar(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def verificar_atualizacao():
    """Descobre a versão mais nova do yt-dlp pelo redirecionamento de releases/latest (sem API, sem limite)."""
    if _VERIFICACAO:
        return _VERIFICACAO
    abridor = urllib.request.build_opener(_SemRedirecionar)
    req = urllib.request.Request(URL_YTDLP_ULTIMA, method="HEAD", headers={"User-Agent": APP_NOME})
    try:
        abridor.open(req, timeout=10)
        return {"ok": False}
    except urllib.error.HTTPError as e:
        destino = e.headers.get("Location", "")
    except Exception:  # noqa: BLE001 - sem internet, etc.
        return {"ok": False}
    ultima = destino.rstrip("/").rsplit("/", 1)[-1]
    if not versao_tupla(ultima):
        return {"ok": False}
    baixada = None
    if os.path.isfile(YTDLP_ATUALIZADO) and YTDLP_ORIGEM == "embutido":
        baixada = versao_zip(YTDLP_ATUALIZADO)
    _VERIFICACAO.update(ok=True, atual=YTDLP_VERSAO, ultima=ultima, baixada=baixada,
                        nova=versao_tupla(ultima) > versao_tupla(baixada or YTDLP_VERSAO))
    return _VERIFICACAO


def versao_zip(caminho):
    try:
        with zipfile.ZipFile(caminho) as z:
            texto = z.read("yt_dlp/version.py").decode("utf-8")
        return next(linha.split("=", 1)[1].strip().strip("'\"") for linha in texto.splitlines()
                    if linha.startswith("__version__"))
    except (OSError, KeyError, StopIteration, zipfile.BadZipFile):
        return None


def atualizar_ytdlp():
    """Baixa o yt-dlp mais recente (zipapp oficial) para a pasta de dados. Vale ao reabrir o programa."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    req = urllib.request.Request(URL_YTDLP, headers={"User-Agent": APP_NOME})
    fd, temp = tempfile.mkstemp(dir=PASTA_DADOS, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(req, timeout=60) as r:
            shutil.copyfileobj(r, f)
        nova = versao_zip(temp)
        if not nova:
            raise ValueError("o arquivo baixado não é o yt-dlp")
        if versao_tupla(nova) <= versao_tupla(YTDLP_VERSAO):
            os.remove(temp)
            return {"ok": True, "versao": YTDLP_VERSAO, "mensagem": f"Você já está na versão mais recente ({YTDLP_VERSAO})."}
        os.replace(temp, YTDLP_ATUALIZADO)
        _VERIFICACAO.update(nova=False, baixada=nova)
        return {"ok": True, "versao": nova, "reiniciar": True,
                "mensagem": f"yt-dlp {nova} baixado. Feche e abra o programa para usar."}
    except Exception as e:  # noqa: BLE001
        if os.path.exists(temp):
            os.remove(temp)
        return {"ok": False, "mensagem": f"Não deu para atualizar: {e}"}


# ---------------------------------------------------------------- qualidades de um link

# Ler o link (página, API e o JavaScript do YouTube) é a parte lenta antes de o download começar.
# A interface pede essa leitura assim que o link é colado; o download e "Ver qualidades" reaproveitam
# o resultado (o yt-dlp baixa direto do JSON, como no --load-info-json) em vez de ler tudo de novo.
PASTA_LINKS = os.path.join(PASTA_DADOS, "links")
VALIDADE_LINK = 20 * 60  # os endereços dos vídeos expiram; depois disso lê de novo
LINKS = {}
TRAVA_LINKS = threading.Lock()


class LeituraLink:
    def __init__(self):
        self.pronto = threading.Event()
        self.info = None
        self.arquivo = None  # JSON do vídeo, para o download (só vídeo único)
        self.erro = None
        self.hora = time.time()

    def valida(self):
        return self.pronto.is_set() and not self.erro and time.time() - self.hora < VALIDADE_LINK


def _chave_link(url, aj):
    return url + "\n" + (aj.get("cookies") if aj.get("cookies") in NAVEGADORES else "")


def _esquecer_link(chave, leitura):
    with TRAVA_LINKS:
        if LINKS.get(chave) is leitura:
            del LINKS[chave]
    if leitura.arquivo:
        try:
            os.remove(leitura.arquivo)
        except OSError:
            pass


def ler_link(url, aj):
    """Lê o link uma vez só: quem pedir o mesmo link enquanto lê espera essa leitura em vez de começar outra."""
    chave = _chave_link(url, aj)
    with TRAVA_LINKS:
        velhas = [(k, l) for k, l in LINKS.items() if l.pronto.is_set() and not l.valida()]
        leitura = LINKS.get(chave)
        dono = leitura is None or (leitura.pronto.is_set() and not leitura.valida())
        if dono:
            leitura = LINKS[chave] = LeituraLink()
    for k, l in velhas:
        if l is not leitura:
            _esquecer_link(k, l)
    if dono:
        opcoes = {"quiet": True, "no_warnings": True, "noplaylist": True, "skip_download": True,
                  "extract_flat": "in_playlist", "js_runtimes": {"deno": {}, "node": {}, "bun": {}, "quickjs": {}}}
        if aj.get("cookies") in NAVEGADORES:
            opcoes["cookiesfrombrowser"] = (aj["cookies"],)
        try:
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                info = ydl.extract_info(url, download=False)
                if info.get("_type", "video") == "video" and info.get("formats"):
                    os.makedirs(PASTA_LINKS, exist_ok=True)
                    arquivo = os.path.join(PASTA_LINKS, uuid.uuid4().hex + ".json")
                    with open(arquivo, "w", encoding="utf-8") as f:
                        json.dump(ydl.sanitize_info(info), f)
                    leitura.arquivo = arquivo
            leitura.info = info
        except Exception as e:  # noqa: BLE001 - quem esperava recebe o mesmo erro
            leitura.erro = e
            _esquecer_link(chave, leitura)
        leitura.hora = time.time()
        leitura.pronto.set()
    leitura.pronto.wait()
    if leitura.erro:
        raise leitura.erro
    return leitura


def preparar_link(url, aj):
    """Começa a ler o link em segundo plano (chamado quando o link é colado)."""
    def ler():
        try:
            ler_link(url, aj)
        except Exception:  # noqa: BLE001 - o erro aparece de novo no download
            pass
    threading.Thread(target=ler, daemon=True).start()


def link_pronto(url, aj, espera=120):
    """A leitura já feita (ou em andamento) deste link, para o download começar sem ler de novo."""
    with TRAVA_LINKS:
        leitura = LINKS.get(_chave_link(url, aj))
    if leitura is None or not leitura.pronto.wait(espera) or not leitura.valida() or not leitura.arquivo:
        return None
    return leitura if os.path.isfile(leitura.arquivo) else None


def listar_formatos(url, aj):
    """Lê o link sem baixar: título, miniatura e as qualidades disponíveis com o tamanho aproximado."""
    info = ler_link(url, aj).info
    base = {"titulo": info.get("title") or url, "miniatura": miniatura_de(info), "duracao": info.get("duration")}
    if info.get("_type") == "playlist" or info.get("entries") is not None:
        n = info.get("playlist_count") or len(list(info.get("entries") or []))
        return dict(base, playlist=n, opcoes=[])

    formatos = info.get("formats") or []
    dur = info.get("duration") or 0

    def tamanho(f):
        t = f.get("filesize") or f.get("filesize_approx")
        if not t and f.get("tbr") and dur:
            t = f["tbr"] * 1000 / 8 * dur
        return int(t) if t else None

    audios = [f for f in formatos if f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none")]
    melhor_audio = max(audios, key=lambda f: (f.get("abr") or f.get("tbr") or 0), default=None)
    preferido = {"h264": ("avc", "h264"), "av1": ("av01",), "vp9": ("vp9", "vp09")}.get(aj.get("codec", "h264"), ())
    por_altura = {}
    for f in formatos:
        if f.get("vcodec") in (None, "none") or not f.get("height") or f.get("ext") == "mhtml":
            continue
        if (f.get("protocol") or "").startswith("m3u8") and any(
                g.get("height") == f["height"] and not (g.get("protocol") or "").startswith("m3u8") for g in formatos):
            continue  # prefere o arquivo direto ao HLS quando os dois existem
        chave = ((f.get("vcodec") or "").startswith(preferido), f.get("tbr") or 0)
        atual = por_altura.get(f["height"])
        if atual is None or chave > atual[0]:
            por_altura[f["height"]] = (chave, f)

    opcoes_lista = []
    for altura in sorted(por_altura, reverse=True):
        f = por_altura[altura][1]
        so_video = f.get("acodec") in (None, "none")
        total = tamanho(f)
        if so_video and melhor_audio and total and tamanho(melhor_audio):
            total += tamanho(melhor_audio)
        codec = (f.get("vcodec") or "").split(".")[0].replace("avc1", "h264").replace("av01", "av1")
        fps = f" {int(f['fps'])}fps" if f.get("fps") and f["fps"] > 30 else ""
        opcoes_lista.append({
            "tipo": "video", "rotulo": f"{altura}p{fps}", "detalhe": codec,
            "format": f"{f['format_id']}+bestaudio/{f['format_id']}" if so_video else f["format_id"],
            "formatMudo": f["format_id"], "tamanho": total,
        })
    if melhor_audio:
        abr = melhor_audio.get("abr")
        opcoes_lista.append({"tipo": "audio", "rotulo": "só áudio",
                             "detalhe": f"{int(abr)} kbps" if abr else (melhor_audio.get("acodec") or ""),
                             "format": melhor_audio["format_id"], "tamanho": tamanho(melhor_audio)})
    return dict(base, opcoes=opcoes_lista)


# ---------------------------------------------------------------- avisos e bandeja

PREFS = {"notificar": True, "bandeja": True}
BANDEJA = None  # ícone perto do relógio (Windows); None quando não deu para criar


def avisar_fim(tarefa):
    if not PREFS.get("notificar") or BANDEJA is None or tarefa.estado not in ("ok", "erro"):
        return
    titulo = tarefa.titulo if tarefa.titulo != tarefa.url else (os.path.basename(tarefa.arquivos[0])
                                                                 if tarefa.arquivos else tarefa.url)
    if tarefa.estado == "ok":
        BANDEJA.notificar("Download concluído", titulo)
    else:
        BANDEJA.notificar("Erro no download", f"{titulo}\n{tarefa.erro or ''}".strip())


# ---------------------------------------------------------------- atualização do próprio programa

REPO_APP = "Harleypop/woni"
_VERIFICACAO_APP = {}


def versao_app():
    return f"{APP_VERSAO}.{BUILD}" if BUILD else APP_VERSAO


def verificar_app():
    """Procura um release mais novo do Woni no GitHub."""
    if _VERIFICACAO_APP:
        return _VERIFICACAO_APP
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO_APP}/releases/latest",
                                 headers={"User-Agent": APP_NOME, "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            dados = json.load(r)
    except urllib.error.HTTPError as e:
        # 404: o repositório é privado ou ainda não tem release público.
        return {"ok": False, "erro": "privado" if e.code == 404 else f"HTTP {e.code}"}
    except Exception:  # noqa: BLE001 - sem internet
        return {"ok": False}
    ultima = (dados.get("tag_name") or "").lstrip("v")
    zip_url = next((a.get("browser_download_url") for a in dados.get("assets") or []
                    if a.get("name", "").lower().endswith(".zip")), None)
    if not versao_tupla(ultima) or not zip_url:
        return {"ok": False}
    nova = BUILD > 0 and versao_tupla(ultima) > versao_tupla(versao_app())
    _VERIFICACAO_APP.update(ok=True, atual=versao_app(), ultima=ultima, nova=nova, zip=zip_url,
                            notas=(dados.get("body") or "")[:500], podeAtualizar=CONGELADO and WINDOWS)
    return _VERIFICACAO_APP


NOMES_EXE = {APP_NOME.lower() + ".exe", "woni downloader.exe", "shark downloader.exe"}  # aceita o nome antigo do programa


def atualizar_app():
    """Baixa o zip do release novo, troca os arquivos ao lado do .exe e reabre o programa."""
    v = verificar_app()
    if not v.get("ok") or not v.get("nova"):
        return {"ok": False, "mensagem": "Não há versão nova do Woni."}
    if not (CONGELADO and WINDOWS):
        return {"ok": False, "mensagem": "A atualização automática só funciona no Woni.exe."}
    pasta = os.path.join(PASTA_DADOS, "atualizacao")
    shutil.rmtree(pasta, ignore_errors=True)
    os.makedirs(pasta)
    destino_zip = os.path.join(pasta, "atualizacao.zip")
    req = urllib.request.Request(v["zip"], headers={"User-Agent": APP_NOME})
    with urllib.request.urlopen(req, timeout=120) as r, open(destino_zip, "wb") as f:
        shutil.copyfileobj(r, f)
    novo = os.path.join(pasta, "novo")
    with zipfile.ZipFile(destino_zip) as z:
        z.extractall(novo)
    exe = next((os.path.join(raiz, a) for raiz, _, arqs in os.walk(novo) for a in arqs
                if a.lower() in NOMES_EXE), None)
    if not exe:
        return {"ok": False, "mensagem": "O pacote baixado não tem o Woni.exe."}
    origem = os.path.dirname(exe)
    atual_exe = sys.executable
    # Se o nome do programa mudou entre as versões, abre o .exe novo e apaga o antigo.
    novo_exe = os.path.join(PASTA_APP, os.path.basename(exe))
    # A troca dos arquivos roda num PowerShell escondido (sem janela de comando). Ele espera o Woni fechar de
    # verdade: no .exe de arquivo único são dois processos (o lançador e o Python), e o Woni.exe só fica livre
    # quando os dois saem. Por isso tenta copiar de novo por até 60 s, anota tudo em log.txt e, se não der,
    # reabre a versão antiga e deixa erro.txt para o programa avisar.
    log = os.path.join(pasta, "log.txt")
    erro = os.path.join(PASTA_DADOS, "erro-atualizacao.txt")
    q = lambda c: "'" + str(c).replace("'", "''") + "'"  # texto entre aspas simples do PowerShell
    pids = ",".join(str(p) for p in {os.getpid(), os.getppid()})
    script = os.path.join(pasta, "atualizar.ps1")
    with open(script, "w", encoding="utf-8-sig") as f:
        f.write(f"""$ErrorActionPreference = 'Continue'
Get-ChildItem Env: | Where-Object {{ $_.Name -like '_MEI*' -or $_.Name -like '_PYI*' }} | ForEach-Object {{ Remove-Item -LiteralPath ('Env:' + $_.Name) }}
$env:PYINSTALLER_RESET_ENVIRONMENT = '1'
$log = {q(log)}
function Anotar($t) {{ Add-Content -LiteralPath $log -Value ((Get-Date -Format 'HH:mm:ss') + ' ' + $t) -Encoding UTF8 }}
Anotar 'esperando o Woni fechar'
foreach ($id in @({pids})) {{
  # Só espera processos do próprio Woni (o "pai" pode ser o Explorer, quando não é o .exe de arquivo único).
  $p = Get-Process -Id $id -ErrorAction SilentlyContinue
  if ($p -and $p.Path -and ($p.Path -eq {q(atual_exe)})) {{
    if (-not $p.WaitForExit(10000)) {{
      Anotar ('o processo ' + $id + ' não fechou sozinho: encerrando')
      Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
      $p.WaitForExit(5000) | Out-Null
    }}
  }}
}}
$ok = $false
for ($i = 1; $i -le 120 -and -not $ok; $i++) {{
  try {{
    Copy-Item -Path (Join-Path {q(origem)} '*') -Destination {q(PASTA_APP)} -Recurse -Force -ErrorAction Stop
    $ok = $true
  }} catch {{
    if ($i % 10 -eq 1) {{ Anotar ('tentativa ' + $i + ': ' + $_.Exception.Message) }}
    Start-Sleep -Milliseconds 500
  }}
}}
if ($ok) {{
  Anotar 'arquivos trocados'
  Remove-Item -LiteralPath {q(erro)} -Force -ErrorAction SilentlyContinue
  if ({q(os.path.normcase(novo_exe))} -ne {q(os.path.normcase(atual_exe))}) {{ Remove-Item -LiteralPath {q(atual_exe)} -Force -ErrorAction SilentlyContinue }}
  Start-Process -FilePath {q(novo_exe)}
}} else {{
  Anotar 'não deu para trocar os arquivos'
  Set-Content -LiteralPath {q(erro)} -Value 'O Windows não deixou trocar os arquivos do Woni. Feche o Woni e tente de novo, ou instale pelo Woni-Setup.exe.' -Encoding UTF8
  Start-Process -FilePath {q(atual_exe)}
}}
""")
    ps = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
    if not os.path.isfile(ps):
        ps = "powershell"
    # Sem janela (CREATE_NO_WINDOW), em grupo próprio e, se o Windows deixar, fora do "job" do Woni:
    # assim continua rodando depois que o Woni fecha.
    cmd = [ps, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", script]
    # O exe é PyInstaller --onefile: as variáveis _MEI*/_PYI* deste processo fariam o Woni novo
    # procurar a pasta temporária do antigo (já apagada) e dar "Failed to load Python DLL".
    ambiente = {k: v for k, v in os.environ.items() if not k.upper().startswith(("_MEI", "_PYI"))}
    ambiente["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    for extra in (0x01000000, 0):  # CREATE_BREAKAWAY_FROM_JOB
        try:
            subprocess.Popen(cmd, creationflags=CREATE_NO_WINDOW | 0x00000200 | extra, close_fds=True, env=ambiente,
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            break
        except OSError:
            if not extra:
                raise
    threading.Timer(0.8, sair_do_programa).start()
    return {"ok": True, "mensagem": f"Atualizando para a versão {v['ultima']}. O Woni vai reabrir sozinho."}


def ler_erro_atualizacao():
    """Aviso deixado pela atualização que não conseguiu trocar os arquivos (mostrado uma vez)."""
    caminho = os.path.join(PASTA_DADOS, "erro-atualizacao.txt")
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            texto = f.read().strip()
        os.remove(caminho)
        return texto
    except OSError:
        return ""


SAINDO = False


def sair_do_programa():
    global SAINDO
    SAINDO = True
    # Fechar a janela e o ícone da bandeja às vezes trava (um espera o outro). Aconteceu na atualização: a janela
    # ficava vazia e o programa não saía. Por isso o processo é encerrado de qualquer jeito em 1,5 s.
    vigia = threading.Timer(1.5, os._exit, (0,))
    vigia.daemon = True
    vigia.start()
    if BANDEJA is not None:
        threading.Thread(target=BANDEJA.parar, daemon=True).start()
    if JANELA is not None:
        try:
            JANELA.destroy()
        except Exception:  # noqa: BLE001
            pass
    os._exit(0)


# ---------------------------------------------------------------- servidor HTTP

def ler_index():
    with open(os.path.join(PASTA_RECURSOS, "index.html"), "rb") as f:
        return f.read()


class Manipulador(BaseHTTPRequestHandler):
    server_version = "Woni"

    def log_message(self, *args):
        pass

    def responder(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        if not isinstance(corpo, bytes):
            corpo = json.dumps(corpo, ensure_ascii=False).encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def origem_valida(self):
        porta = self.server.server_address[1]
        permitidas = {f"http://127.0.0.1:{porta}", f"http://localhost:{porta}"}
        return self.headers.get("Origin") in permitidas

    def do_GET(self):
        rota = urlparse(self.path).path
        if rota in ("/", "/index.html"):
            self.responder(200, ler_index(), "text/html; charset=utf-8")
        elif rota == "/idiomas.js":
            with open(os.path.join(PASTA_RECURSOS, "idiomas.js"), "rb") as f:
                self.responder(200, f.read(), "text/javascript; charset=utf-8")
        elif rota.startswith("/api/midia/"):
            cortador.servir(self, rota.rsplit("/", 1)[1], "previa=1" in urlparse(self.path).query)
        elif rota == "/api/corte/status":
            try:
                self.responder(200, cortador.status((parse_qs(urlparse(self.path).query).get("id") or [""])[0]))
            except cortador.ErroCorte as e:
                self.responder(404, {"erro": str(e)})
        elif rota == "/api/tarefas":
            with TRAVA_LISTA:
                tarefas = [TAREFAS[i].json() for i in ORDEM]
            self.responder(200, tarefas)
        elif rota == "/api/verificar-atualizacao":
            self.responder(200, verificar_atualizacao())
        elif rota == "/api/app-atualizacao":
            self.responder(200, verificar_app())
        elif rota == "/api/info":
            self.responder(200, {"app": APP_NOME, "versao": versao_app(), "ytdlp": YTDLP_VERSAO, "origem": YTDLP_ORIGEM,
                                 "bandeja": BANDEJA is not None,
                                 "pastaPadrao": pasta_padrao(), "ffmpeg": bool(shutil.which("ffmpeg")),
                                 "ffprobe": bool(shutil.which("ffprobe")), "nativo": bool(JANELA),
                                 "erroAtualizacao": ler_erro_atualizacao()})
        else:
            self.responder(404, {"erro": "não encontrado"})

    def do_HEAD(self):
        rota = urlparse(self.path).path
        if rota.startswith("/api/midia/"):
            cortador.servir(self, rota.rsplit("/", 1)[1], "previa=1" in urlparse(self.path).query)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if not self.origem_valida():
            return self.responder(403, {"erro": "origem não permitida"})
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            dados = json.loads(self.rfile.read(min(tamanho, 1_000_000)) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self.responder(400, {"erro": "JSON inválido"})
        rota = urlparse(self.path).path
        try:
            if rota == "/api/baixar":
                url = str(dados.get("url", "")).strip()
                modo = dados.get("modo", "auto")
                if not url.lower().startswith(("http://", "https://")):
                    return self.responder(400, {"erro": "Cole um link que comece com http:// ou https://"})
                if modo not in ("auto", "audio", "mudo"):
                    return self.responder(400, {"erro": "modo inválido"})
                ajustes = dados.get("ajustes") or {}
                try:
                    montar_opcoes(modo, dict(AJUSTES_PADRAO, **ajustes))
                except ValueError as e:
                    return self.responder(400, {"erro": str(e)})
                if ajustes.get("simultaneos"):
                    VAGAS.ajustar(ajustes["simultaneos"])
                tarefa = nova_tarefa(url, modo, ajustes)
                self.responder(200, tarefa.json())
            elif rota == "/api/abrir-pasta":
                self.responder(200, {"pasta": abrir_pasta(dados.get("pasta"))})
            elif rota == "/api/colar":
                self.responder(200, {"texto": ler_area_transferencia()})
            elif rota == "/api/escolher-pasta":
                pasta = escolher_pasta(dados.get("pasta"))
                self.responder(200, {"pasta": pasta})
            elif rota == "/api/parar":
                for i in dados.get("ids") or list(ORDEM):
                    if i in TAREFAS and TAREFAS[i].estado in ("fila", "baixando"):
                        TAREFAS[i].update(parar=True)
                self.responder(200, {"ok": True})
            elif rota == "/api/repetir":
                for i in dados.get("ids") or []:
                    if i in TAREFAS and TAREFAS[i].estado in ("erro", "parado"):
                        repetir(TAREFAS[i])
                self.responder(200, {"ok": True})
            elif rota == "/api/mostrar-arquivo":
                tarefa = TAREFAS.get(dados.get("id"))
                if not tarefa:
                    return self.responder(404, {"erro": "não encontrado"})
                if tarefa.arquivos:
                    self.responder(200, {"caminho": mostrar_arquivo(tarefa.arquivos[0])})
                else:
                    self.responder(200, {"pasta": abrir_pasta(tarefa.pasta or tarefa.ajustes.get("pasta"))})
            elif rota in ("/api/remover", "/api/limpar"):
                ids = (dados.get("ids") or []) if rota == "/api/remover" else list(ORDEM)
                with TRAVA_LISTA:
                    for i in ids:
                        if i in TAREFAS and TAREFAS[i].estado in FINAIS:
                            ORDEM.remove(i)
                            del TAREFAS[i]
                salvar_historico()
                self.responder(200, {"ok": True})
            elif rota.startswith("/api/corte/"):
                try:
                    self.responder(200, rota_corte(rota.rsplit("/", 1)[1], dados))
                except cortador.ErroCorte as e:
                    self.responder(400, {"erro": str(e)})
            elif rota == "/api/atualizar":
                self.responder(200, atualizar_ytdlp())
            elif rota == "/api/preparar":
                url = str(dados.get("url", "")).strip()
                if url.lower().startswith(("http://", "https://")) and " " not in url:
                    preparar_link(url, dados.get("ajustes") or {})
                self.responder(200, {"ok": True})
            elif rota == "/api/formatos":
                url = str(dados.get("url", "")).strip()
                if not url.lower().startswith(("http://", "https://")):
                    return self.responder(400, {"erro": "Cole um link que comece com http:// ou https://"})
                try:
                    self.responder(200, listar_formatos(url, dados.get("ajustes") or {}))
                except yt_dlp.utils.DownloadError as e:
                    msg = limpar_erro(e.msg if hasattr(e, "msg") else e)
                    self.responder(400, {"erro": explicar(msg)})
            elif rota == "/api/preferencias":
                for k in PREFS:
                    if k in dados:
                        PREFS[k] = bool(dados[k])
                self.responder(200, PREFS)
            elif rota == "/api/app-atualizar":
                self.responder(200, atualizar_app())
            elif rota == "/api/mostrar-janela":
                # Outra cópia do programa foi aberta: ela pede para esta janela aparecer e depois fecha.
                trazer_janela_para_frente()
                self.responder(200, {"ok": True})
            else:
                self.responder(404, {"erro": "não encontrado"})
        except Exception as e:  # noqa: BLE001
            self.responder(500, {"erro": str(e)})


JANELA = None


# ---------------------------------------------------------------- uma cópia só

ARQ_INSTANCIA = os.path.join(PASTA_DADOS, "instancia.json")
_MUTEX = None  # fica aberto enquanto o programa roda; o Windows solta sozinho quando o processo acaba


def ja_esta_aberto():
    """True se já existe outro Woni aberto nesta sessão do Windows."""
    global _MUTEX
    if WINDOWS:
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.CreateMutexW.restype = ctypes.c_void_p
        _MUTEX = k32.CreateMutexW(None, False, "Local\\Woni_UmaCopia")
        return bool(_MUTEX) and k32.GetLastError() == 183  # ERROR_ALREADY_EXISTS
    return _avisar_janela_aberta(tentativas=1)


def _avisar_janela_aberta(tentativas=20):
    """Pede para a cópia que já está aberta mostrar a janela. Devolve True se ela respondeu."""
    if WINDOWS:
        try:
            import ctypes
            ctypes.windll.user32.AllowSetForegroundWindow(-1)  # ASFW_ANY: deixa a outra cópia vir para a frente
        except Exception:  # noqa: BLE001
            pass
    for i in range(tentativas):
        try:
            with open(ARQ_INSTANCIA, encoding="utf-8") as f:
                porta = int(json.load(f)["porta"])
            origem = f"http://127.0.0.1:{porta}"
            req = urllib.request.Request(origem + "/api/mostrar-janela", data=b"{}", method="POST",
                                         headers={"Content-Type": "application/json", "Origin": origem})
            with urllib.request.urlopen(req, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:  # noqa: BLE001 - a outra cópia pode estar abrindo ainda; tenta de novo
            pass
        if i + 1 < tentativas:
            time.sleep(0.5)
    return False


def registrar_instancia(porta):
    try:
        os.makedirs(PASTA_DADOS, exist_ok=True)
        with open(ARQ_INSTANCIA, "w", encoding="utf-8") as f:
            json.dump({"porta": porta, "pid": os.getpid()}, f)
    except OSError:
        pass


def trazer_janela_para_frente():
    if JANELA is None:
        return
    try:
        JANELA.show()
        JANELA.restore()
    except Exception:  # noqa: BLE001
        pass
    if WINDOWS:
        try:
            import ctypes
            u32 = ctypes.windll.user32
            u32.FindWindowW.restype = ctypes.c_void_p
            hwnd = u32.FindWindowW(None, APP_NOME)
            if hwnd:
                hwnd = ctypes.c_void_p(hwnd)
                if u32.IsIconic(hwnd):
                    u32.ShowWindow(hwnd, 9)  # SW_RESTORE
                u32.SetForegroundWindow(hwnd)
        except Exception:  # noqa: BLE001
            pass


def escolher_pasta(atual):
    if not JANELA:
        return None
    import webview
    tipo = getattr(getattr(webview, "FileDialog", None), "FOLDER", None) or webview.FOLDER_DIALOG
    pasta = os.path.expanduser(atual or "") or pasta_padrao()
    res = JANELA.create_file_dialog(tipo, directory=pasta if os.path.isdir(pasta) else "")
    return res[0] if res else None


def rota_corte(acao, dados):
    """Aba "Cortar": abrir um arquivo, fazer a prévia, cortar, acompanhar e parar."""
    if acao == "escolher":
        if not JANELA:
            raise cortador.ErroCorte("Digite o caminho do arquivo.")
        import webview
        tipo = getattr(getattr(webview, "FileDialog", None), "OPEN", None) or webview.OPEN_DIALOG
        pasta = dados.get("pasta") or pasta_padrao()
        res = JANELA.create_file_dialog(tipo, directory=pasta if os.path.isdir(pasta) else "",
                                        file_types=cortador.FILTRO_DIALOGO)
        if not res:
            return {"cancelado": True}
        return cortador.abrir(res[0] if isinstance(res, (list, tuple)) else res)
    if acao == "abrir":
        tarefa = TAREFAS.get(dados.get("id") or "")
        if tarefa:
            midia = cortador.EXT_VIDEO + cortador.EXT_AUDIO
            arquivo = next((a for a in tarefa.arquivos
                            if os.path.isfile(a) and os.path.splitext(a)[1].lower().lstrip(".") in midia), None)
            if not arquivo:
                raise cortador.ErroCorte("O arquivo deste download não está mais na pasta.")
            return cortador.abrir(arquivo)
        return cortador.abrir(dados.get("caminho"))
    if acao == "previa":
        return cortador.previa(dados.get("token"))
    if acao == "salvar":
        return cortador.cortar(dados.get("token"), dados.get("inicio"), dados.get("fim"),
                               preciso=dados.get("preciso", True) is not False, som=dados.get("som", True) is not False)
    if acao == "parar":
        return cortador.parar(dados.get("id"))
    if acao == "mostrar":
        arquivo = cortador.arquivo_do_trabalho(dados.get("id"))
        if not arquivo:
            raise cortador.ErroCorte("Arquivo não encontrado.")
        return {"caminho": mostrar_arquivo(arquivo)}
    raise cortador.ErroCorte("não encontrado")


def iniciar_servidor(porta):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    servidor.daemon_threads = True
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def main():
    global JANELA
    args = sys.argv[1:]
    carregar_historico()
    cortador.limpar_previas()
    if "--server" in args:
        porta = int(args[args.index("--port") + 1]) if "--port" in args else 8765
        servidor = iniciar_servidor(porta)
        print(f"{APP_NOME} (yt-dlp {YTDLP_VERSAO}, {YTDLP_ORIGEM}) em http://127.0.0.1:{servidor.server_address[1]}")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        return

    global BANDEJA
    # Clicou no atalho com o Woni já aberto (talvez escondido na bandeja): mostra a janela dele e sai.
    if ja_esta_aberto():
        _avisar_janela_aberta()
        return

    shutil.rmtree(PASTA_LINKS, ignore_errors=True)  # leituras de links da última vez já expiraram
    import webview
    servidor = iniciar_servidor(0)  # porta livre
    registrar_instancia(servidor.server_address[1])
    url = f"http://127.0.0.1:{servidor.server_address[1]}/"
    JANELA = webview.create_window(APP_NOME, url, width=1200, height=720, min_size=(640, 480),
                                   background_color="#111111")

    import bandeja
    BANDEJA = bandeja.criar(os.path.join(PASTA_RECURSOS, "icone.ico"), trazer_janela_para_frente, sair_do_programa)
    avisou = []

    def ao_fechar():
        # Com o ícone na bandeja, fechar a janela só esconde: os downloads continuam.
        if BANDEJA is not None and PREFS.get("bandeja") and not SAINDO:
            JANELA.hide()
            if not avisou:
                avisou.append(1)
                BANDEJA.notificar("O Woni continua aberto",
                                  "Ele fica perto do relógio. Clique no ícone para abrir, ou com o botão direito em Sair.")
            return False
        return True

    JANELA.events.closing += ao_fechar
    # Sem isso o pywebview abre em modo privado e os ajustes (localStorage) somem ao fechar.
    opcoes_janela = dict(private_mode=False, storage_path=os.path.join(PASTA_DADOS, "janela"))
    # Ícone da janela e da barra de tarefas lido do .ico (com todos os tamanhos). Sem isso o pywebview
    # pega só o ícone de 32 px do .exe, que fica embaçado em telas com escala de 125% ou mais.
    icone = os.path.join(PASTA_RECURSOS, "icone.ico")
    if os.path.isfile(icone):
        opcoes_janela["icon"] = icone
    try:
        webview.start(**opcoes_janela)
    except TypeError:  # pywebview antigo, sem o parâmetro icon
        opcoes_janela.pop("icon", None)
        webview.start(**opcoes_janela)
    sair_do_programa()


if __name__ == "__main__":
    main()
