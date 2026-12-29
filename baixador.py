"""Woni - baixador de vídeos (yt-dlp + ffmpeg) numa janela nativa.

Uso:
    python baixador.py              abre a janela (pywebview)
    python baixador.py --server     só o servidor, em http://127.0.0.1:8765 (teste no navegador)
    python baixador.py --server --port 9000
"""
import copy
import json
import os
import re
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
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_NOME = "Woni"
APP_VERSAO = "1.9"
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
# Até a 1.7 a pasta se chamava SharkDownloader: muda de nome uma vez, levando histórico, ajustes e o login do
# Telegram. Se não der (outro programa usando um arquivo dela), continua usando a pasta antiga.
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
    "pasta": "", "playlist": False, "cookies": "", "simultaneos": 3,
    "legendas": "nao", "legendasIdioma": "pt", "legendasAuto": True, "capaAudio": True,
    "limite": "0", "playlistMax": "0", "telegramQuantos": "20",
}
IDIOMAS_LEGENDA = {"pt": ["pt.*"], "en": ["en.*"], "es": ["es.*"], "pt+en": ["pt.*", "en.*"], "todos": ["all", "-live_chat"]}
FORMATOS_CAPA = {"mp3", "m4a", "opus", "ogg", "melhor"}  # wav não aceita capa


def segundos(v):
    """'1:20', '01:02:03', '95' ou 95 -> segundos (float). Vazio -> None."""
    if v is None or v == "":
        return None
    if isinstance(v, (int, float)):
        return float(v)
    partes = str(v).strip().replace(",", ".").split(":")
    try:
        total = 0.0
        for p in partes:
            total = total * 60 + float(p or 0)
        return total
    except ValueError:
        raise ValueError(f"Tempo inválido: {v}. Use minutos:segundos, por exemplo 1:20.")


def rotulo_tempo(s):
    s = int(s)
    h, m, ss = s // 3600, s % 3600 // 60, s % 60
    return f"{h}h{m:02d}m{ss:02d}s" if h else f"{m}m{ss:02d}s"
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
    elif modo == "gif":
        sufixo += " (gif)"
    corte = aj.get("corte") or {}
    inicio, fim = segundos(corte.get("inicio")), segundos(corte.get("fim"))
    if inicio is not None or fim is not None:
        if inicio is not None and fim is not None and fim <= inicio:
            raise ValueError("O fim do trecho precisa vir depois do início.")
        sufixo += f" (trecho {rotulo_tempo(inicio or 0)}-{rotulo_tempo(fim) if fim is not None else 'fim'})"
    modelo = f"%(title).150B{sufixo} [%(id)s].%(ext)s"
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
    limite = int(aj.get("limite") or 0)  # KB/s por download
    if limite > 0:
        opcoes["ratelimit"] = limite * 1024
    maximo = int(aj.get("playlistMax") or 0)
    if maximo > 0:
        opcoes["playlistend"] = maximo
    if inicio is not None or fim is not None:
        opcoes["download_ranges"] = yt_dlp.utils.download_range_func(
            None, [(inicio or 0, fim if fim is not None else float("inf"))])
        opcoes["force_keyframes_at_cuts"] = True  # corte no segundo exato (reconverte as pontas)

    formato = aj.get("formato", "auto")
    codec = aj.get("codec", "h264")
    if formato == "webm" and codec == "h264":
        codec = "vp9"  # webm não aceita h264

    if modo in ("auto", "mudo", "gif"):
        ordem = []
        # GIF sai com no máximo 480 px de largura: baixar mais que 720p só deixaria tudo mais lento.
        altura = 720 if modo == "gif" else ALTURAS.get(aj.get("qualidade", "1080"), 1080)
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
    elif modo in ("mudo", "gif"):
        opcoes["format"] = "bv*/b"
    else:
        raise ValueError("modo inválido")

    escolhido = aj.get("formatoEscolhido")  # qualidade escolhida na lista do link (só para aquele download)
    if escolhido:
        opcoes["format"] = escolhido + ("" if modo == "audio" else "/" + opcoes["format"])

    legendas = aj.get("legendas", "nao")
    if legendas in ("arquivo", "embutir") and modo not in ("audio", "gif"):
        idioma = aj.get("legendasIdioma", "pt")
        opcoes.update(writesubtitles=True, subtitleslangs=IDIOMAS_LEGENDA.get(idioma, [idioma + ".*"]),
                      # Automáticas em "todos" seriam dezenas de traduções (e o YouTube bloqueia).
                      writeautomaticsub=bool(aj.get("legendasAuto", True)) and idioma != "todos")
        if legendas == "embutir":
            opcoes["postprocessors"].append({"key": "FFmpegEmbedSubtitle", "already_have_subtitle": False})
        else:
            opcoes["postprocessors"].append({"key": "FFmpegSubtitlesConvertor", "format": "srt", "when": "before_dl"})

    if modo == "audio" and aj.get("capaAudio", True):
        opcoes["postprocessors"].append({"key": "FFmpegMetadata", "add_metadata": True, "add_chapters": False})
        if aj.get("audioFormato", "mp3") in FORMATOS_CAPA:
            opcoes["writethumbnail"] = True
            opcoes["outtmpl"] = {"default": opcoes["outtmpl"], "pl_thumbnail": ""}
            opcoes["postprocessors"].append({"key": "EmbedThumbnail", "already_have_thumbnail": False})
    return opcoes, pasta, formato


GIF_MAX_SEGUNDOS = 30


def video_para_gif(caminho, segundos_max=None):
    """Converte o vídeo em GIF (15 fps, até 480 px de largura, paleta própria) e apaga o vídeo."""
    destino = os.path.splitext(caminho)[0] + ".gif"
    filtro = ("fps=15,scale='min(480,iw)':-2:flags=lanczos,split[a][b];"
              "[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5")
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", caminho]
    if segundos_max:
        cmd += ["-t", str(segundos_max)]
    cmd += ["-vf", filtro, "-an", "-loop", "0", destino]
    cod, _, err = rodar(cmd)
    if cod != 0 or not os.path.exists(destino):
        raise yt_dlp.utils.PostProcessingError("ffmpeg (gif): " + (err.strip()[-300:] or "não gerou o arquivo"))
    if os.path.abspath(destino) != os.path.abspath(caminho):
        os.remove(caminho)
    return destino


class Finalizar(PostProcessor):
    """Roda depois de o arquivo chegar na pasta: tira o áudio (mudo), converte em GIF (modo GIF) e registra o arquivo."""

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

        elif self.modo == "gif":
            # Modo GIF: qualquer vídeo vira GIF. Sem trecho escolhido, vídeos longos viram GIF só dos
            # primeiros segundos, porque um GIF de vários minutos teria centenas de MB.
            _, dur = ffprobe_streams(caminho)
            dur = dur or info.get("duration") or 0
            limite = GIF_MAX_SEGUNDOS if dur > GIF_MAX_SEGUNDOS else None
            caminho = video_para_gif(caminho, limite)


        info["filepath"] = caminho
        self.tarefa.arquivos.append(caminho)
        return [], info


# ---------------------------------------------------------------- Telegram
# O yt-dlp só pega vídeos do Telegram. Aqui o post público é lido direto pela página de
# incorporação (t.me/canal/123?embed=1), que traz as fotos e os vídeos do post (inclusive álbuns).
# Chats e grupos privados (t.me/c/...) exigiriam login com a conta do Telegram.

TELEGRAM_SITE = "https://t.me"
TELEGRAM_RE = re.compile(
    r"^https?://(?:www\.)?(?:t|telegram)\.me/(?:s/)?(?P<canal>[A-Za-z0-9_]+)/(?P<id>\d+)(?:/(?P<id2>\d+))?(?:/(?P<id3>\d+))?/?(?P<resto>[?#].*)?$",
    re.I)


class TelegramErro(Exception):
    """Erro já explicado em português."""


from telegram_conta import ContaTelegram, ErroConta  # noqa: E402

CONTA = ContaTelegram(PASTA_DADOS)


# Canal inteiro: t.me/nome_do_canal (sem número de post).
TELEGRAM_CANAL_RE = re.compile(
    r"^https?://(?:www\.)?(?:t|telegram)\.me/(?:s/)?(?P<canal>[A-Za-z][A-Za-z0-9_]{3,})/?(?:[?#].*)?$", re.I)
TELEGRAM_RESERVADOS = {"joinchat", "addstickers", "addemoji", "addlist", "addtheme", "share", "proxy", "socks",
                       "login", "setlanguage", "boost", "contact", "invoice", "confirmphone", "iv", "nft", "giftcode"}


def canal_telegram(url):
    m = TELEGRAM_CANAL_RE.match((url or "").strip())
    if m and m.group("canal").lower() not in TELEGRAM_RESERVADOS:
        return m.group("canal")
    return None


def eh_telegram(url):
    return bool(TELEGRAM_RE.match((url or "").strip())) or bool(canal_telegram(url))


def _texto_limpo(classe, html):
    from yt_dlp.utils import clean_html, get_element_by_class
    t = clean_html(get_element_by_class(classe, html) or "")
    return " ".join(t.split()) if t else ""


def ler_post_telegram(html, canal, msg_id):
    """Lê a página de incorporação de um post: devolve (autor, texto, itens).
    Cada item é {"tipo": "foto"|"video", "id", "url"}; vídeo sem url = grande demais para a web."""
    if "tgme_widget_message_error" in html:
        erro = _texto_limpo("tgme_widget_message_error", html)
        if "not found" in erro.lower():
            raise TelegramErro("Post do Telegram não encontrado: o link está errado, o post foi apagado "
                               "ou o canal é privado.")
        raise TelegramErro("O Telegram não mostrou esse post: " + erro)
    autor = _texto_limpo("tgme_widget_message_owner_name", html)
    texto = _texto_limpo("tgme_widget_message_text", html)

    itens, vistos = [], set()
    for m in re.finditer(r'<a\s+class="tgme_widget_message_(photo_wrap|video_player)\b[^"]*"[^>]*>', html):
        tag = m.group(0)
        href = re.search(r'href="[^"]*?/(\d+)(?:\?[^"]*)?"', tag)
        item_id = href.group(1) if href else msg_id
        if m.group(1) == "photo_wrap":
            u = re.search(r"background-image:url\('([^']+)'\)", tag)
            item = {"tipo": "foto", "id": item_id, "url": u.group(1) if u else None}
        else:
            fim = html.find("</a>", m.end())
            corpo = html[m.end():fim if fim != -1 else None]
            u = re.search(r'<video[^>]+src="([^"]+)"', corpo)
            capa = re.search(r"tgme_widget_message_video_thumb\"[^>]*background-image:url\('([^']+)'\)", corpo)
            item = {"tipo": "video", "id": item_id, "url": u.group(1) if u else None,
                    "capa": capa.group(1) if capa else None}
        if item["url"]:
            item["url"] = item["url"].replace("&amp;", "&")
            if item["url"].startswith("//"):
                item["url"] = "https:" + item["url"]
        if item["url"] in vistos and item["url"]:
            continue
        vistos.add(item["url"])
        if item["tipo"] == "foto" and not item["url"]:
            continue
        itens.append(item)

    # Vídeos redondos e outros <video> fora do player normal.
    for u in re.findall(r'<video[^>]+src="([^"]+)"', html):
        u = u.replace("&amp;", "&")
        if u not in vistos:
            vistos.add(u)
            itens.append({"tipo": "video", "id": msg_id, "url": u})
    return autor, texto, itens


def eh_imagem(caminho):
    return caminho.lower().endswith((".jpg", ".jpeg", ".png", ".webp"))


def pasta_de(opcoes):
    modelo = opcoes["outtmpl"]
    return os.path.dirname(modelo["default"] if isinstance(modelo, dict) else modelo)


def _opcoes_telegram(tarefa, opcoes):
    """Fotos: sem conversão nenhuma, só salvar. Vídeos: passam pelos mesmos ajustes dos outros sites."""
    sem = ("format_sort", "merge_output_format", "download_ranges", "force_keyframes_at_cuts",
           "writesubtitles", "writeautomaticsub", "writethumbnail", "ratelimit")
    op_foto = {k: v for k, v in opcoes.items() if k not in sem}
    op_foto.update(postprocessors=[], format="b", outtmpl=os.path.join(pasta_de(opcoes), MODELO_NOME))
    op_video = dict(opcoes)
    if tarefa.modo == "auto":
        op_video["format"] = "b"  # o Telegram entrega um único arquivo com vídeo e áudio
    return op_foto, op_video


def _salvar_item(tarefa, info, foto, op_foto, op_video, formato, aj):
    with yt_dlp.YoutubeDL(op_foto if foto else op_video) as ydl:
        ydl.add_post_processor(Finalizar(tarefa, "auto" if foto else tarefa.modo, formato), when="after_move")
        ydl.process_ie_result(info, download=True)


def _sem_itens(grandes, so_fotos, logado):
    if grandes:
        if logado:
            return "Não deu para baixar esse vídeo."
        return ("Esse vídeo é grande demais para a versão web do Telegram. Entre na sua conta do Telegram em "
                "Ajustes > Telegram para baixar vídeos de qualquer tamanho.")
    if so_fotos:
        return "Esse post só tem fotos. Escolha o modo Vídeo (auto) para baixá-las."
    return "Esse post do Telegram não tem foto nem vídeo."


def _titulo_post(texto, nome, msg_id):
    texto = " ".join((texto or "").split())
    return texto[:100].rstrip() or f"{nome} {msg_id}"


def _quantos_posts(aj):
    try:
        return max(1, min(1000, int(aj.get("telegramQuantos") or 20)))
    except (TypeError, ValueError):
        return 20


def baixar_telegram(tarefa, opcoes, formato, aj):
    canal_inteiro = canal_telegram(tarefa.url)
    if canal_inteiro:
        if CONTA.logado():
            return baixar_canal_conta(tarefa, opcoes, formato, aj, canal_inteiro)
        return baixar_canal_web(tarefa, opcoes, formato, aj, canal_inteiro)

    m = TELEGRAM_RE.match(tarefa.url.strip())
    canal = m.group("canal")
    numeros = [n for n in (m.group("id"), m.group("id2"), m.group("id3")) if n]
    privado = canal.lower() == "c"
    if privado and len(numeros) < 2:
        raise TelegramErro("Link do Telegram incompleto. Copie o link do post de novo.")
    chat_id = numeros[0] if privado else None
    msg_id = numeros[-1]
    so_um = "single" in (m.group("resto") or "")

    if CONTA.logado():
        return baixar_telegram_conta(tarefa, opcoes, formato, aj, canal, chat_id, msg_id, so_um)
    if privado:
        raise TelegramErro("Esse link é de um canal ou grupo privado. Entre na sua conta do Telegram em "
                           "Ajustes > Telegram para baixar.")

    pagina = f"{TELEGRAM_SITE}/{canal}/" + "/".join(numeros)
    with yt_dlp.YoutubeDL(dict(opcoes, postprocessors=[])) as ydl:
        html = ydl.urlopen(pagina + "?embed=1&mode=tme").read().decode("utf-8", "replace")
    autor, texto, itens = ler_post_telegram(html, canal, msg_id)
    if so_um and any(i["id"] == msg_id for i in itens):
        itens = [i for i in itens if i["id"] == msg_id]

    titulo = _titulo_post(texto, autor or canal, msg_id)
    tarefa.update(titulo=titulo)
    grandes = [i for i in itens if not i["url"]]
    itens = [i for i in itens if i["url"]]
    so_fotos = itens and all(i["tipo"] == "foto" for i in itens)
    entradas = [(titulo, texto, autor, i) for i in itens]
    if not _baixar_itens_web(tarefa, canal, entradas, opcoes, formato, aj):
        raise TelegramErro(_sem_itens(grandes, so_fotos, False))


def _capa_item(item):
    return item.get("capa") or (item["url"] if item["tipo"] == "foto" else None)


def _baixar_itens_web(tarefa, canal, entradas, opcoes, formato, aj):
    """Baixa itens lidos das páginas públicas. Devolve False se não sobrou nada para baixar no modo escolhido."""
    if tarefa.modo != "auto":  # áudio e mudo só fazem sentido para vídeo
        entradas = [e for e in entradas if e[3]["tipo"] == "video"]
    if not entradas:
        return False
    if not tarefa.miniatura:
        tarefa.update(miniatura=next((_capa_item(e[3]) for e in entradas if _capa_item(e[3])), None))
    op_foto, op_video = _opcoes_telegram(tarefa, opcoes)
    primeiro_erro = None
    for n, (titulo, texto, autor, item) in enumerate(entradas, 1):
        if tarefa.parar:
            raise yt_dlp.utils.DownloadCancelled("parado")
        info = {
            "id": f"{canal}-{item['id']}", "title": titulo, "description": texto or None,
            "channel": autor or None, "channel_id": canal, "url": item["url"],
            "ext": "jpg" if item["tipo"] == "foto" else "mp4",
            "webpage_url": f"{TELEGRAM_SITE}/{canal}/{item['id']}",
            "extractor": "telegram", "extractor_key": "Telegram",
        }
        if len(entradas) > 1:
            info.update(playlist_index=n, n_entries=len(entradas))
        try:
            _salvar_item(tarefa, info, item["tipo"] == "foto", op_foto, op_video, formato, aj)
        except yt_dlp.utils.DownloadError as e:
            if tarefa.parar:
                raise
            primeiro_erro = primeiro_erro or e
    if primeiro_erro and not tarefa.arquivos:
        raise primeiro_erro
    return True


def ler_canal_web(html, canal):
    """Lê uma página t.me/s/canal: devolve (nome do canal, [(id, autor, texto, itens)], menor id da página)."""
    nome = _texto_limpo("tgme_channel_info_header_title", html)
    posts, ids = [], []
    for bloco in re.split(r'(?=<div class="tgme_widget_message_wrap)', html)[1:]:
        m = re.search(r'data-post="[^"/]+/(\d+)"', bloco)
        if not m:
            continue
        pid = m.group(1)
        ids.append(int(pid))
        try:
            autor, texto, itens = ler_post_telegram(bloco, canal, pid)
        except TelegramErro:
            continue
        itens = [i for i in itens if i["url"]]
        if itens:
            posts.append((int(pid), autor, texto, itens))
    return nome, posts, (min(ids) if ids else None)


def baixar_canal_web(tarefa, opcoes, formato, aj, canal):
    """Últimos N posts com foto/vídeo de um canal público, pela página t.me/s/canal (sem login)."""
    quantos = _quantos_posts(aj)
    tarefa.update(titulo=f"Canal {canal}", titulo_fixo=True)
    posts, nome, antes = {}, "", None
    with yt_dlp.YoutubeDL(dict(opcoes, postprocessors=[])) as ydl:
        for pagina in range(60):
            if tarefa.parar:
                raise yt_dlp.utils.DownloadCancelled("parado")
            url = f"{TELEGRAM_SITE}/s/{canal}" + (f"?before={antes}" if antes else "")
            html = ydl.urlopen(url).read().decode("utf-8", "replace")
            nome_pag, lidos, menor = ler_canal_web(html, canal)
            nome = nome or nome_pag
            if menor is None:
                if pagina == 0:
                    raise TelegramErro("Esse link não é de um canal público do Telegram (ou o canal não deixa ver "
                                       "as mensagens na web). Se for privado, entre na sua conta em Ajustes > Telegram.")
                break
            for pid, autor, texto, itens in lidos:
                if tarefa.modo != "auto":  # áudio/mudo: só posts com vídeo contam
                    itens = [i for i in itens if i["tipo"] == "video"]
                if itens:
                    posts[pid] = (autor, texto, itens)
            if len(posts) >= quantos or (antes is not None and menor >= antes) or menor <= 1:
                break
            antes = menor
    escolhidos = sorted(posts.items(), reverse=True)[:quantos]
    nome = nome or canal
    tarefa.update(titulo=f"{nome} · últimos {len(escolhidos)} posts")
    entradas = [(_titulo_post(texto, nome, pid), texto, autor or nome, item)
                for pid, (autor, texto, itens) in escolhidos for item in itens]
    if not _baixar_itens_web(tarefa, canal, entradas, opcoes, formato, aj):
        raise TelegramErro("Não achei posts com " + ("vídeo" if tarefa.modo != "auto" else "foto ou vídeo") +
                           " nesse canal.")


def _erros_telethon():
    try:
        from telethon import errors as tg_erros
    except ImportError:
        raise TelegramErro("Faltou a biblioteca telethon nesta versão do programa.")
    return tg_erros


def baixar_telegram_conta(tarefa, opcoes, formato, aj, canal, chat_id, msg_id, so_um):
    """Baixa pela conta do usuário: funciona em canais e grupos privados, em qualidade original."""
    from telegram_conta import tipo_midia
    tg_erros = _erros_telethon()
    try:
        texto, autor, msgs = CONTA.listar_post(canal, chat_id, msg_id, so_um)
    except ErroConta as e:
        raise TelegramErro(str(e))
    except (tg_erros.ChannelPrivateError, tg_erros.ChatForbiddenError):
        raise TelegramErro("Sua conta não tem acesso a esse canal ou grupo. Entre nele pelo Telegram e tente de novo.")
    except tg_erros.RPCError as e:
        raise TelegramErro(f"O Telegram recusou o pedido: {e}")
    if so_um:
        msgs = [x for x in msgs if x.id == int(msg_id)] or msgs

    titulo = _titulo_post(texto, autor or canal, msg_id)
    tarefa.update(titulo=titulo)
    so_fotos = msgs and all(tipo_midia(x) == "foto" for x in msgs)
    entradas = [(titulo, " ".join((texto or "").split()), autor, x) for x in msgs]
    if not _baixar_msgs_conta(tarefa, canal, chat_id, entradas, opcoes, formato, aj):
        raise TelegramErro(_sem_itens([], so_fotos, True))


def baixar_canal_conta(tarefa, opcoes, formato, aj, canal):
    """Últimos N posts com foto/vídeo de um canal, pela conta."""
    tg_erros = _erros_telethon()
    quantos = _quantos_posts(aj)
    tarefa.update(titulo=f"Canal {canal}", titulo_fixo=True)
    try:
        nome, msgs = CONTA.listar_canal(canal, quantos, so_video=tarefa.modo != "auto")
    except ErroConta as e:
        raise TelegramErro(str(e))
    except (tg_erros.ChannelPrivateError, tg_erros.ChatForbiddenError):
        raise TelegramErro("Sua conta não tem acesso a esse canal ou grupo. Entre nele pelo Telegram e tente de novo.")
    except tg_erros.RPCError as e:
        raise TelegramErro(f"O Telegram recusou o pedido: {e}")
    nome = nome or canal
    posts = len({x.grouped_id or ("m", x.id) for x in msgs})
    tarefa.update(titulo=f"{nome} · últimos {posts} posts")
    entradas = [(_titulo_post(x.message, nome, x.id), " ".join((x.message or "").split()), nome, x) for x in msgs]
    if not _baixar_msgs_conta(tarefa, canal, None, entradas, opcoes, formato, aj):
        raise TelegramErro("Não achei posts com " + ("vídeo" if tarefa.modo != "auto" else "foto ou vídeo") +
                           " nesse canal.")


def _baixar_msgs_conta(tarefa, canal, chat_id, entradas, opcoes, formato, aj):
    """Baixa mensagens pela conta e passa cada arquivo pelo yt-dlp (modos, formato, corte)."""
    from telegram_conta import Cancelado, tipo_midia
    tg_erros = _erros_telethon()
    if tarefa.modo != "auto":
        entradas = [e for e in entradas if tipo_midia(e[3]) == "video"]
    if not entradas:
        return False

    op_foto, op_video = _opcoes_telegram(tarefa, opcoes)
    op_foto["enable_file_urls"] = op_video["enable_file_urls"] = True
    temp = tempfile.mkdtemp(prefix=".woni-telegram-", dir=pasta_de(opcoes))
    base_id = chat_id if chat_id else canal
    primeiro_erro = None
    try:
        for n, (titulo, texto, autor, msg) in enumerate(entradas, 1):
            if tarefa.parar:
                raise yt_dlp.utils.DownloadCancelled("parado")
            inicio = time.time()
            parte = f"{n} de {len(entradas)}" if len(entradas) > 1 else ""

            def progresso(atual, total, inicio=inicio, parte=parte):
                passou = max(time.time() - inicio, 0.001)
                vel = atual / passou
                tarefa.update(estado="baixando", parte=parte, velocidade=vel, tamanho=total or None,
                              porcentagem=min(100.0, atual * 100 / total) if total else 0.0,
                              eta=(total - atual) / vel if total and vel else None)

            try:
                caminho = CONTA.baixar_midia(msg, temp, progresso, lambda: tarefa.parar)
            except Cancelado:
                raise yt_dlp.utils.DownloadCancelled("parado")
            except tg_erros.RPCError as e:
                primeiro_erro = primeiro_erro or TelegramErro(f"O Telegram recusou o download: {e}")
                continue
            if not caminho or not os.path.exists(caminho):
                continue
            foto = tipo_midia(msg) == "foto"
            ext = os.path.splitext(caminho)[1].lstrip(".").lower() or ("jpg" if foto else "mp4")
            info = {
                "id": f"{base_id}-{msg.id}", "title": titulo, "description": texto or None,
                "channel": autor or None, "url": Path(caminho).as_uri(), "ext": ext,
                "webpage_url": f"https://t.me/{canal}/" + (f"{chat_id}/" if chat_id else "") + str(msg.id),
                "extractor": "telegram", "extractor_key": "Telegram",
            }
            if len(entradas) > 1:
                info.update(playlist_index=n, n_entries=len(entradas))
            try:
                _salvar_item(tarefa, info, foto, op_foto, op_video, formato, aj)
            except yt_dlp.utils.DownloadError as e:
                if tarefa.parar:
                    raise
                primeiro_erro = primeiro_erro or e
            finally:
                try:
                    os.remove(caminho)
                except OSError:
                    pass
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    if not tarefa.miniatura and any(eh_imagem(a) for a in tarefa.arquivos):
        tarefa.update(miniatura=f"/api/miniatura?id={tarefa.id}")
    if primeiro_erro and not tarefa.arquivos:
        raise primeiro_erro
    return True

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
        self.titulo_fixo = False  # canal inteiro: o título não vira o de cada post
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
                "miniatura": self.miniatura, "trecho": bool((self.ajustes or {}).get("corte")),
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
                campos = {} if tarefa.titulo_fixo else {"titulo": info.get("title") or tarefa.titulo}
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
            if eh_telegram(tarefa.url):
                baixar_telegram(tarefa, opcoes, formato, aj)
                cod = 0
            else:
                with yt_dlp.YoutubeDL(opcoes) as ydl:
                    ydl.add_post_processor(Finalizar(tarefa, tarefa.modo, formato), when="after_move")
                    cod = ydl.download([tarefa.url])
            if tarefa.arquivos:
                total = sum(os.path.getsize(a) for a in tarefa.arquivos if os.path.exists(a))
                tarefa.update(estado="ok", porcentagem=100.0, tamanho=total or tarefa.tamanho)
            else:
                falhou(tarefa, "Nenhum arquivo foi salvo." if cod == 0 else "Falha no download.")
        except yt_dlp.utils.DownloadCancelled:
            tarefa.update(estado="parado", velocidade=None, eta=None)
        except TelegramErro as e:
            tarefa.update(estado="erro", erro=str(e), detalhe=None, velocidade=None, eta=None)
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

def listar_formatos(url, aj):
    """Lê o link sem baixar: título, miniatura e as qualidades disponíveis com o tamanho aproximado."""
    if eh_telegram(url):
        return {"telegram": True}
    opcoes = {"quiet": True, "no_warnings": True, "noplaylist": True, "skip_download": True,
              "extract_flat": "in_playlist", "js_runtimes": {"deno": {}, "node": {}, "bun": {}, "quickjs": {}}}
    if aj.get("cookies") in NAVEGADORES:
        opcoes["cookiesfrombrowser"] = (aj["cookies"],)
    with yt_dlp.YoutubeDL(opcoes) as ydl:
        info = ydl.extract_info(url, download=False)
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
    apagar_antigo = (f'del /f /q "{atual_exe}" >nul 2>&1'
                     if os.path.normcase(novo_exe) != os.path.normcase(atual_exe) else "")
    script = os.path.join(pasta, "atualizar.bat")
    with open(script, "w", encoding="utf-8") as f:
        f.write(f"""@echo off
chcp 65001 >nul
:espera
tasklist /FI "PID eq {os.getpid()}" 2>nul | find "{os.getpid()}" >nul && (timeout /t 1 /nobreak >nul & goto espera)
xcopy /E /Y /Q /I "{origem}\\*" "{PASTA_APP}" >nul
{apagar_antigo}
start "" "{novo_exe}"
""")
    subprocess.Popen(["cmd", "/c", script], creationflags=0x00000008 | 0x00000200, close_fds=True)  # DETACHED, NEW_GROUP
    threading.Timer(0.8, sair_do_programa).start()
    return {"ok": True, "mensagem": f"Atualizando para a versão {v['ultima']}. O Woni vai reabrir sozinho."}


SAINDO = False


def sair_do_programa():
    global SAINDO
    SAINDO = True
    if BANDEJA is not None:
        BANDEJA.parar()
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
        elif rota == "/api/tarefas":
            with TRAVA_LISTA:
                tarefas = [TAREFAS[i].json() for i in ORDEM]
            self.responder(200, tarefas)
        elif rota == "/api/verificar-atualizacao":
            self.responder(200, verificar_atualizacao())
        elif rota == "/api/telegram":
            self.responder(200, CONTA.status())
        elif rota == "/api/app-atualizacao":
            self.responder(200, verificar_app())
        elif rota == "/api/miniatura":
            tarefa = TAREFAS.get((parse_qs(urlparse(self.path).query).get("id") or [""])[0])
            foto = next((a for a in (tarefa.arquivos if tarefa else []) if eh_imagem(a) and os.path.exists(a)), None)
            if not foto:
                return self.responder(404, {"erro": "não encontrado"})
            with open(foto, "rb") as f:
                ext = os.path.splitext(foto)[1].lower().lstrip(".")
                self.responder(200, f.read(), "image/" + {"jpg": "jpeg"}.get(ext, ext))
        elif rota == "/api/info":
            self.responder(200, {"app": APP_NOME, "versao": versao_app(), "ytdlp": YTDLP_VERSAO, "origem": YTDLP_ORIGEM,
                                 "bandeja": BANDEJA is not None,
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
                if modo not in ("auto", "audio", "mudo", "gif"):
                    return self.responder(400, {"erro": "modo inválido"})
                ajustes = dados.get("ajustes") or {}
                try:
                    montar_opcoes(modo, dict(AJUSTES_PADRAO, **ajustes))  # tempo do trecho inválido etc.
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
            elif rota.startswith("/api/telegram/"):
                acao = rota.rsplit("/", 1)[1]
                try:
                    if acao == "codigo":
                        r = CONTA.enviar_codigo(dados.get("apiId", ""), dados.get("apiHash", ""), dados.get("telefone", ""))
                    elif acao == "entrar":
                        r = CONTA.entrar(dados.get("codigo"), dados.get("senha"))
                    elif acao == "sair":
                        r = CONTA.sair()
                    else:
                        return self.responder(404, {"erro": "não encontrado"})
                except ErroConta as e:
                    return self.responder(400, {"erro": str(e)})
                except ImportError:
                    return self.responder(500, {"erro": "Faltou a biblioteca telethon nesta versão do programa."})
                except Exception as e:  # noqa: BLE001
                    if "connect" in str(e).lower() or isinstance(e, (OSError, TimeoutError)):
                        return self.responder(500, {"erro": "Sem conexão com o Telegram. Confira a internet."})
                    return self.responder(500, {"erro": f"O Telegram recusou: {e}"})
                self.responder(200, r)
            elif rota == "/api/atualizar":
                self.responder(200, atualizar_ytdlp())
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


def iniciar_servidor(porta):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    servidor.daemon_threads = True
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def main():
    global JANELA
    args = sys.argv[1:]
    carregar_historico()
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
