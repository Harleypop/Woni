"""Shark Downloader - baixador de vídeos (yt-dlp + ffmpeg) numa janela nativa.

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
import urllib.request
import uuid
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

APP_NOME = "Shark Downloader"
CONGELADO = getattr(sys, "frozen", False)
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
    PASTA_DADOS = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), "SharkDownloader")
else:
    PASTA_DADOS = os.path.join(os.path.expanduser("~"), ".local", "share", "SharkDownloader")
YTDLP_ATUALIZADO = os.path.join(PASTA_DADOS, "yt-dlp.zip")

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


def ffprobe_streams(caminho):
    cod, out, _ = rodar(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name:format=duration",
                         "-of", "json", caminho])
    if cod != 0:
        return [], None
    dados = json.loads(out or "{}")
    dur = dados.get("format", {}).get("duration")
    return dados.get("streams", []), float(dur) if dur else None


# ---------------------------------------------------------------- opções do yt-dlp

ALTURAS = {"max": None, "8k": 4320, "4k": 2160, "1440": 1440, "1080": 1080, "720": 720,
           "480": 480, "360": 360, "240": 240, "144": 144}
CODECS = {"h264": "vcodec:h264", "av1": "vcodec:av01", "vp9": "vcodec:vp9"}
AJUSTES_PADRAO = {
    "qualidade": "1080", "codec": "h264", "formato": "auto",
    "audioFormato": "mp3", "bitrate": "320",
    "pasta": "", "gif": True, "playlist": False, "cookies": "",
}
NAVEGADORES = {"chrome", "edge", "firefox", "brave", "opera"}
MODELO_NOME = "%(title).150B [%(id)s].%(ext)s"


def pasta_padrao():
    return os.path.join(os.path.expanduser("~"), "Downloads", "Baixador")


def montar_opcoes(modo, aj):
    """Traduz modo + ajustes da interface em opções do yt-dlp."""
    pasta = os.path.expanduser(aj.get("pasta") or "") or pasta_padrao()
    modelo = MODELO_NOME
    if modo == "mudo":
        # Nome próprio para não sobrescrever (nem ser confundido com) a versão normal.
        modelo = "%(title).150B (mudo) [%(id)s].%(ext)s"
    opcoes = {
        "outtmpl": os.path.join(pasta, modelo),
        "windowsfilenames": True,
        "noplaylist": not aj.get("playlist"),
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "postprocessors": [],
        # O YouTube exige um runtime de JavaScript: usa o primeiro que achar (deno.exe ao lado do .exe, ou instalado).
        "js_runtimes": {"deno": {}, "node": {}, "bun": {}, "quickjs": {}},
    }
    if aj.get("cookies") in NAVEGADORES:
        opcoes["cookiesfrombrowser"] = (aj["cookies"],)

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
    return opcoes, pasta, formato


class Finalizar(PostProcessor):
    """Roda depois de o arquivo chegar na pasta: tira o áudio (mudo), converte GIF do X e registra o arquivo."""

    def __init__(self, tarefa, modo, formato, gif):
        super().__init__(None)
        self.tarefa, self.modo, self.formato, self.gif = tarefa, modo, formato, gif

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

        elif self.gif and self.modo == "auto" and info.get("extractor_key") == "Twitter":
            streams, dur = ffprobe_streams(caminho)
            dur = dur or info.get("duration") or 0
            sem_audio = not any(s.get("codec_type") == "audio" for s in streams)
            if sem_audio and 0 < dur < 60:
                destino = os.path.splitext(caminho)[0] + ".gif"
                filtro = ("fps=15,scale='min(480,iw)':-2:flags=lanczos,split[a][b];"
                          "[a]palettegen[p];[b][p]paletteuse")
                cod, _, err = rodar(["ffmpeg", "-y", "-v", "error", "-i", caminho, "-vf", filtro, "-loop", "0", destino])
                if cod != 0:
                    raise yt_dlp.utils.PostProcessingError("ffmpeg (gif): " + err.strip()[-300:])
                os.remove(caminho)
                caminho = destino

        info["filepath"] = caminho
        self.tarefa.arquivos.append(caminho)
        return [], info


# ---------------------------------------------------------------- tarefas

class Tarefa:
    def __init__(self, url, modo):
        self.id = uuid.uuid4().hex[:10]
        self.url, self.modo = url, modo
        self.titulo = url
        self.estado = "fila"  # fila | baixando | processando | ok | erro | parado
        self.porcentagem = 0.0
        self.velocidade = None
        self.eta = None
        self.parte = ""
        self.erro = None
        self.arquivos = []
        self.pasta = None
        self.tamanho = None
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
                "erro": self.erro, "arquivos": [os.path.basename(a) for a in self.arquivos],
                "tamanho": self.tamanho, "criado": self.criado, "pasta": self.pasta,
            }


TAREFAS = {}
ORDEM = []
VAGAS = threading.Semaphore(3)


def limpar_erro(msg):
    msg = str(msg)
    for prefixo in ("ERROR: ", "\x1b[0;31mERROR:\x1b[0m "):
        if msg.startswith(prefixo):
            msg = msg[len(prefixo):]
    return msg.strip()


def baixar(tarefa, ajustes):
    with VAGAS:
        if tarefa.parar:
            return tarefa.update(estado="parado")
        try:
            aj = dict(AJUSTES_PADRAO, **(ajustes or {}))
            opcoes, pasta, formato = montar_opcoes(tarefa.modo, aj)
            os.makedirs(pasta, exist_ok=True)

            tarefa.update(pasta=pasta)

            def progresso(d):
                if tarefa.parar:
                    raise yt_dlp.utils.DownloadCancelled("parado")
                info = d.get("info_dict") or {}
                campos = {"titulo": info.get("title") or tarefa.titulo}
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
                    campos["parte"] = "vídeo" if tem_v and not tem_a else "áudio" if tem_a and not tem_v else ""
                elif d["status"] == "finished":
                    campos["porcentagem"] = 100.0
                tarefa.update(**campos)

            def pos_processo(d):
                if d["status"] == "started":
                    tarefa.update(estado="processando", eta=None, velocidade=None, parte="")

            opcoes["progress_hooks"] = [progresso]
            opcoes["postprocessor_hooks"] = [pos_processo]
            with yt_dlp.YoutubeDL(opcoes) as ydl:
                ydl.add_post_processor(Finalizar(tarefa, tarefa.modo, formato, aj.get("gif")), when="after_move")
                cod = ydl.download([tarefa.url])
            if tarefa.arquivos:
                total = sum(os.path.getsize(a) for a in tarefa.arquivos if os.path.exists(a))
                tarefa.update(estado="ok", porcentagem=100.0, tamanho=total or tarefa.tamanho)
            else:
                tarefa.update(estado="erro", erro="Nenhum arquivo foi salvo." if cod == 0 else "Falha no download.")
        except yt_dlp.utils.DownloadCancelled:
            tarefa.update(estado="parado", velocidade=None, eta=None)
        except yt_dlp.utils.DownloadError as e:
            if tarefa.parar:
                return tarefa.update(estado="parado", velocidade=None, eta=None)
            tarefa.update(estado="erro", erro=limpar_erro(e.msg if hasattr(e, "msg") else e))
        except Exception as e:  # noqa: BLE001 - qualquer falha vira mensagem na lista
            tarefa.update(estado="erro", erro=limpar_erro(e) or e.__class__.__name__)


def nova_tarefa(url, modo, ajustes):
    tarefa = Tarefa(url, modo)
    TAREFAS[tarefa.id] = tarefa
    ORDEM.insert(0, tarefa.id)
    threading.Thread(target=baixar, args=(tarefa, ajustes), daemon=True).start()
    return tarefa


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


def atualizar_ytdlp():
    """Baixa o yt-dlp mais recente (zipapp oficial) para a pasta de dados. Vale ao reabrir o programa."""
    os.makedirs(PASTA_DADOS, exist_ok=True)
    req = urllib.request.Request(URL_YTDLP, headers={"User-Agent": APP_NOME})
    fd, temp = tempfile.mkstemp(dir=PASTA_DADOS, suffix=".part")
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(req, timeout=60) as r:
            shutil.copyfileobj(r, f)
        with zipfile.ZipFile(temp) as z:
            texto = z.read("yt_dlp/version.py").decode("utf-8")
        nova = next(linha.split("=", 1)[1].strip().strip("'\"") for linha in texto.splitlines()
                    if linha.startswith("__version__"))
        if versao_tupla(nova) <= versao_tupla(YTDLP_VERSAO):
            os.remove(temp)
            return {"ok": True, "versao": YTDLP_VERSAO, "mensagem": f"Você já está na versão mais recente ({YTDLP_VERSAO})."}
        os.replace(temp, YTDLP_ATUALIZADO)
        return {"ok": True, "versao": nova, "reiniciar": True,
                "mensagem": f"yt-dlp {nova} baixado. Feche e abra o programa para usar."}
    except Exception as e:  # noqa: BLE001
        if os.path.exists(temp):
            os.remove(temp)
        return {"ok": False, "mensagem": f"Não deu para atualizar: {e}"}


# ---------------------------------------------------------------- servidor HTTP

def ler_index():
    with open(os.path.join(PASTA_RECURSOS, "index.html"), "rb") as f:
        return f.read()


class Manipulador(BaseHTTPRequestHandler):
    server_version = "SharkDownloader"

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
        elif rota == "/api/tarefas":
            self.responder(200, [TAREFAS[i].json() for i in ORDEM])
        elif rota == "/api/info":
            self.responder(200, {"app": APP_NOME, "ytdlp": YTDLP_VERSAO, "origem": YTDLP_ORIGEM,
                                 "pastaPadrao": pasta_padrao(), "ffmpeg": bool(shutil.which("ffmpeg")),
                                 "ffprobe": bool(shutil.which("ffprobe")), "nativo": bool(JANELA)})
        else:
            self.responder(404, {"erro": "não encontrado"})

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
                tarefa = nova_tarefa(url, modo, dados.get("ajustes") or {})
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
            elif rota == "/api/remover":
                for i in dados.get("ids") or []:
                    if i in TAREFAS and TAREFAS[i].estado in ("ok", "erro", "parado"):
                        ORDEM.remove(i)
                        del TAREFAS[i]
                self.responder(200, {"ok": True})
            elif rota == "/api/limpar":
                for i in list(ORDEM):
                    if TAREFAS[i].estado in ("ok", "erro", "parado"):
                        ORDEM.remove(i)
                        del TAREFAS[i]
                self.responder(200, {"ok": True})
            elif rota == "/api/atualizar":
                self.responder(200, atualizar_ytdlp())
            else:
                self.responder(404, {"erro": "não encontrado"})
        except Exception as e:  # noqa: BLE001
            self.responder(500, {"erro": str(e)})


JANELA = None


def escolher_pasta(atual):
    if not JANELA:
        return None
    import webview
    tipo = getattr(getattr(webview, "FileDialog", None), "FOLDER", None) or webview.FOLDER_DIALOG
    pasta = os.path.expanduser(atual or "") or pasta_padrao()
    res = JANELA.create_file_dialog(tipo, directory=pasta if os.path.isdir(pasta) else "")
    return res[0] if res else None


def iniciar_servidor(porta):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    servidor.daemon_threads = True
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def main():
    global JANELA
    args = sys.argv[1:]
    if "--server" in args:
        porta = int(args[args.index("--port") + 1]) if "--port" in args else 8765
        servidor = iniciar_servidor(porta)
        print(f"{APP_NOME} (yt-dlp {YTDLP_VERSAO}, {YTDLP_ORIGEM}) em http://127.0.0.1:{servidor.server_address[1]}")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        return

    import webview
    servidor = iniciar_servidor(0)  # porta livre
    url = f"http://127.0.0.1:{servidor.server_address[1]}/"
    JANELA = webview.create_window(APP_NOME, url, width=920, height=680, min_size=(640, 480),
                                   background_color="#111111")
    webview.start()


if __name__ == "__main__":
    main()
