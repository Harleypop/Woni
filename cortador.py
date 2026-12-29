"""Woni - aba "Cortar": abre um vídeo (ou áudio) do PC, mostra na janela e salva um trecho com o ffmpeg.

A interface toca o arquivo por /api/midia/<token> (com suporte a Range, para poder pular no vídeo).
Cada corte ou prévia roda como um trabalho em segundo plano; a interface consulta o andamento.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
import time
import uuid

WINDOWS = os.name == "nt"
CREATE_NO_WINDOW = 0x08000000

EXT_VIDEO = ("mp4", "mkv", "webm", "mov", "avi", "m4v", "wmv", "flv", "ts", "mts", "m2ts", "3gp", "mpg", "mpeg", "ogv")
EXT_AUDIO = ("mp3", "m4a", "aac", "opus", "ogg", "wav", "flac", "wma")
TIPOS_MIME = {
    "mp4": "video/mp4", "m4v": "video/mp4", "mov": "video/mp4", "webm": "video/webm", "mkv": "video/webm",
    "ogv": "video/ogg", "mp3": "audio/mpeg", "m4a": "audio/mp4", "aac": "audio/aac", "opus": "audio/ogg",
    "ogg": "audio/ogg", "wav": "audio/wav", "flac": "audio/flac",
}

ARQUIVOS = {}  # token -> {"caminho", "previa", ...}
TRABALHOS = {}  # id -> Trabalho
TRAVA = threading.Lock()
PASTA_PREVIAS = os.path.join(tempfile.gettempdir(), "woni-previas")


class ErroCorte(Exception):
    pass


def _rodar(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       creationflags=CREATE_NO_WINDOW if WINDOWS else 0)
    return p.returncode, p.stdout, p.stderr


def sondar(caminho):
    """Lê duração, tamanho da imagem e quais faixas o arquivo tem."""
    if not shutil.which("ffprobe"):
        raise ErroCorte("O ffprobe.exe não está ao lado do programa.")
    cod, out, err = _rodar(["ffprobe", "-v", "error", "-show_entries",
                            "stream=codec_type,codec_name,width,height:stream_disposition=attached_pic:format=duration",
                            "-of", "json", caminho])
    if cod != 0:
        raise ErroCorte("Não deu para ler este arquivo. Ele é mesmo um vídeo ou áudio?")
    dados = json.loads(out or "{}")
    video = [s for s in dados.get("streams", []) if s.get("codec_type") == "video"
             and not (s.get("disposition") or {}).get("attached_pic")]
    audio = [s for s in dados.get("streams", []) if s.get("codec_type") == "audio"]
    try:
        duracao = float(dados.get("format", {}).get("duration") or 0)
    except ValueError:
        duracao = 0
    if not video and not audio:
        raise ErroCorte("Este arquivo não tem vídeo nem som.")
    return {
        "duracao": duracao,
        "video": bool(video), "audio": bool(audio),
        "largura": video[0].get("width") if video else None,
        "altura": video[0].get("height") if video else None,
        "codecVideo": video[0].get("codec_name") if video else None,
        "codecAudio": audio[0].get("codec_name") if audio else None,
    }


def abrir(caminho):
    caminho = os.path.abspath(os.path.expanduser(str(caminho or "").strip().strip('"')))
    if not os.path.isfile(caminho):
        raise ErroCorte("Arquivo não encontrado.")
    info = sondar(caminho)
    token = uuid.uuid4().hex
    with TRAVA:
        ARQUIVOS[token] = {"caminho": caminho, "previa": None, **info}
    return {"token": token, "nome": os.path.basename(caminho), "pasta": os.path.dirname(caminho),
            "tamanho": os.path.getsize(caminho), "url": f"/api/midia/{token}", **info}


def caminho_da_midia(token, previa=False):
    with TRAVA:
        a = ARQUIVOS.get(token)
    if not a:
        return None
    return a["previa"] if previa else a["caminho"]


def servir(manipulador, token, previa=False):
    """Envia o arquivo para o <video>, respeitando o cabeçalho Range (necessário para pular no vídeo)."""
    caminho = caminho_da_midia(token, previa)
    if not caminho or not os.path.isfile(caminho):
        return manipulador.responder(404, {"erro": "não encontrado"})
    total = os.path.getsize(caminho)
    inicio, fim = 0, total - 1
    m = re.match(r"bytes=(\d*)-(\d*)", manipulador.headers.get("Range") or "")
    if m and (m.group(1) or m.group(2)):
        if m.group(1):
            inicio = int(m.group(1))
            if m.group(2):
                fim = min(int(m.group(2)), total - 1)
        else:  # bytes=-500: os últimos 500
            inicio = max(0, total - int(m.group(2)))
        if inicio > fim or inicio >= total:
            manipulador.send_response(416)
            manipulador.send_header("Content-Range", f"bytes */{total}")
            manipulador.end_headers()
            return
        manipulador.send_response(206)
        manipulador.send_header("Content-Range", f"bytes {inicio}-{fim}/{total}")
    else:
        manipulador.send_response(200)
    ext = os.path.splitext(caminho)[1].lower().lstrip(".")
    manipulador.send_header("Content-Type", TIPOS_MIME.get(ext, "application/octet-stream"))
    manipulador.send_header("Accept-Ranges", "bytes")
    manipulador.send_header("Content-Length", str(fim - inicio + 1))
    manipulador.send_header("Cache-Control", "no-store")
    manipulador.end_headers()
    if manipulador.command == "HEAD":
        return
    try:
        with open(caminho, "rb") as f:
            f.seek(inicio)
            falta = fim - inicio + 1
            while falta > 0:
                bloco = f.read(min(256 * 1024, falta))
                if not bloco:
                    break
                manipulador.wfile.write(bloco)
                falta -= len(bloco)
    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
        pass  # o <video> fecha a conexão quando pula para outro ponto


# ---------------------------------------------------------------- trabalhos (corte e prévia)

class Trabalho:
    def __init__(self, tipo, duracao):
        self.id = uuid.uuid4().hex[:10]
        self.tipo = tipo
        self.duracao = max(duracao or 0, 0.001)
        self.estado = "rodando"  # rodando | ok | erro | parado
        self.porcentagem = 0.0
        self.arquivo = None
        self.erro = None
        self.processo = None
        self.parar = False

    def json(self):
        return {"id": self.id, "tipo": self.tipo, "estado": self.estado, "porcentagem": round(self.porcentagem, 1),
                "arquivo": os.path.basename(self.arquivo) if self.arquivo else None,
                "pasta": os.path.dirname(self.arquivo) if self.arquivo else None, "erro": self.erro}


def _rodar_ffmpeg(trabalho, cmd, destino, ao_terminar=None):
    """Roda o ffmpeg lendo o andamento (-progress) e apaga o arquivo pela metade se falhar ou parar."""
    cmd = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-loglevel", "error", "-progress", "pipe:1", "-nostats"] + cmd
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
                             errors="replace", creationflags=CREATE_NO_WINDOW if WINDOWS else 0)
    except FileNotFoundError:
        trabalho.estado, trabalho.erro = "erro", "O ffmpeg.exe não está ao lado do programa."
        return
    trabalho.processo = p
    erros = []
    threading.Thread(target=lambda: erros.extend(p.stderr), daemon=True).start()
    for linha in p.stdout:
        chave, _, valor = linha.strip().partition("=")
        if chave in ("out_time_us", "out_time_ms") and valor.isdigit():
            trabalho.porcentagem = min(99.0, int(valor) / 1e6 / trabalho.duracao * 100)
    p.wait()
    if trabalho.parar:
        trabalho.estado = "parado"
    elif p.returncode == 0 and os.path.isfile(destino) and os.path.getsize(destino) > 0:
        if ao_terminar:
            ao_terminar()
        else:
            trabalho.arquivo = destino
        trabalho.estado, trabalho.porcentagem = "ok", 100.0
        return
    else:
        msg = "".join(erros).strip().splitlines()
        trabalho.estado = "erro"
        trabalho.erro = "O ffmpeg não conseguiu cortar: " + (msg[-1][:300] if msg else f"código {p.returncode}")
    try:
        os.remove(destino)
    except OSError:
        pass


def _rotulo(s):
    s = int(round(s))
    h, m, ss = s // 3600, s % 3600 // 60, s % 60
    return f"{h}h{m:02d}m{ss:02d}s" if h else f"{m}m{ss:02d}s"


def _nome_livre(pasta, base, ext):
    destino = os.path.join(pasta, f"{base}.{ext}")
    n = 2
    while os.path.exists(destino):
        destino = os.path.join(pasta, f"{base} ({n}).{ext}")
        n += 1
    return destino


def _novo(trabalho, alvo, *args):
    with TRAVA:
        TRABALHOS[trabalho.id] = trabalho
    threading.Thread(target=alvo, args=(trabalho, *args), daemon=True).start()
    return trabalho.json()


def cortar(token, inicio, fim, preciso=True, som=True):
    with TRAVA:
        a = ARQUIVOS.get(token)
    if not a:
        raise ErroCorte("Abra o vídeo de novo.")
    try:
        inicio, fim = max(0.0, float(inicio)), float(fim)
    except (TypeError, ValueError):
        raise ErroCorte("Início ou fim inválido.")
    if a["duracao"]:
        fim = min(fim, a["duracao"])
    if fim - inicio < 0.1:
        raise ErroCorte("O trecho precisa ter pelo menos um décimo de segundo.")
    if not a["video"] and not som:
        raise ErroCorte("Este arquivo só tem som: não dá para tirar o som.")
    origem = a["caminho"]
    pasta = os.path.dirname(origem)
    base, ext = os.path.splitext(os.path.basename(origem))
    ext = ext.lower().lstrip(".") or "mp4"
    nome = f"{base} (corte {_rotulo(inicio)}-{_rotulo(fim)}{'' if som or not a['audio'] else ', mudo'})"
    duracao = fim - inicio
    entrada = ["-ss", f"{inicio:.3f}", "-i", origem, "-t", f"{duracao:.3f}"]
    if not a["video"]:
        # Só áudio: copiar já fica preciso (os quadros de áudio são curtíssimos) e não perde qualidade.
        cmd = entrada + ["-map", "0:a", "-c", "copy"]
    elif preciso:
        # Reconverte o vídeo: começa exatamente no ponto escolhido. Sai em mp4 (H.264 + AAC), que abre em todo lugar.
        ext = "mp4"
        cmd = entrada + ["-map", "0:v:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                         "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        cmd += (["-map", "0:a:0?", "-c:a", "aac", "-b:a", "192k"] if som else ["-an"])
    else:
        # Rápido: copia sem reconverter. O começo cai no quadro-chave anterior (pode adiantar uns segundos).
        cmd = entrada + ["-map", "0:v:0", "-c", "copy", "-avoid_negative_ts", "make_zero"]
        cmd += (["-map", "0:a?"] if som else ["-an"])
        if ext in ("mp4", "m4v", "mov"):
            cmd += ["-movflags", "+faststart"]
    cmd += ["-sn", "-dn", "-map_metadata", "0"]
    destino = _nome_livre(pasta, nome, ext)
    if not os.access(pasta, os.W_OK):
        raise ErroCorte("Não dá para salvar na pasta do vídeo. Copie o vídeo para outra pasta e tente de novo.")
    trabalho = Trabalho("corte", duracao)
    return _novo(trabalho, _rodar_ffmpeg, cmd + [destino], destino)


def _fazer_previa(trabalho, token, origem, destino):
    cmd = ["-i", origem, "-map", "0:v:0", "-map", "0:a:0?", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "28",
           "-vf", "scale=-2:'min(480,ih)'", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
           "-movflags", "+faststart", "-sn", "-dn", destino]

    def registrar():
        with TRAVA:
            if token in ARQUIVOS:
                ARQUIVOS[token]["previa"] = destino

    _rodar_ffmpeg(trabalho, cmd, destino, registrar)


def previa(token):
    """Para formatos que a janela não toca (HEVC, AVI, WMV...): faz uma cópia leve em mp4 só para assistir."""
    with TRAVA:
        a = ARQUIVOS.get(token)
    if not a:
        raise ErroCorte("Abra o vídeo de novo.")
    os.makedirs(PASTA_PREVIAS, exist_ok=True)
    destino = os.path.join(PASTA_PREVIAS, token + ".mp4")
    trabalho = Trabalho("previa", a["duracao"])
    return _novo(trabalho, _fazer_previa, token, a["caminho"], destino)


def status(job_id):
    with TRAVA:
        t = TRABALHOS.get(job_id)
    if not t:
        raise ErroCorte("não encontrado")
    return t.json()


def parar(job_id):
    with TRAVA:
        t = TRABALHOS.get(job_id)
    if t and t.estado == "rodando" and t.processo:
        t.parar = True
        try:
            t.processo.terminate()
        except OSError:
            pass
    return {"ok": True}


def arquivo_do_trabalho(job_id):
    with TRAVA:
        t = TRABALHOS.get(job_id)
    return t.arquivo if t else None


def limpar_previas():
    """Apaga as prévias que sobraram de uma vez anterior."""
    try:
        agora = time.time()
        for nome in os.listdir(PASTA_PREVIAS):
            c = os.path.join(PASTA_PREVIAS, nome)
            if agora - os.path.getmtime(c) > 3600:
                os.remove(c)
    except OSError:
        pass


FILTRO_DIALOGO = (
    "Vídeos e áudios (" + ";".join("*." + e for e in EXT_VIDEO + EXT_AUDIO) + ")",
    "Todos os arquivos (*.*)",
)
