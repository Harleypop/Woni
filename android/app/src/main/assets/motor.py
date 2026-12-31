"""Motor do Woni para Android: um Python que fica aberto com o yt-dlp já carregado.

O youtubedl-android abre um Python novo a cada comando (ler o link, baixar), e só abrir o Python e carregar o
yt-dlp leva alguns segundos no celular. Este script fica rodando e recebe os comandos pela entrada padrão,
uma linha JSON por comando:
    {"id": "...", "args": ["-f", "...", "https://..."]}   roda o yt-dlp com esses argumentos (igual à linha de comando)
    {"parar": "id"}                                         para o download desse comando
e responde pela saída padrão, uma linha JSON por evento:
    {"pronto": "versão"}                                    yt-dlp carregado
    {"id": "...", "c": "o" | "e", "l": "linha"}             cada linha que o yt-dlp escreveria (o = saída, e = erros)
    {"id": "...", "fim": código, "erro": "..."}             terminou (0 = deu certo)

Uso: python motor.py <caminho do yt-dlp (zipapp)>
"""
import copy
import json
import os
import sys
import threading
import traceback

sys.path.insert(0, sys.argv[1])
for fluxo in (sys.stdin, sys.stdout, sys.stderr):
    try:
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import yt_dlp  # noqa: E402
from yt_dlp.postprocessor.ffmpeg import FFmpegPostProcessor  # noqa: E402
from yt_dlp.utils import DownloadCancelled, expand_path  # noqa: E402

# O FormatSorter guarda os limites do format_sort num dicionário da CLASSE: com vários downloads no mesmo
# Python, um herdaria o "res:720" do outro. Cada ordenação ganha sua própria cópia (igual ao baixador.py).
try:
    from yt_dlp.utils import FormatSorter as _FormatSorter
    _format_sorter_init = _FormatSorter.__init__

    def _format_sorter_isolado(self, *args, **kwargs):
        self.settings = copy.deepcopy(type(self).settings)
        _format_sorter_init(self, *args, **kwargs)

    _FormatSorter.__init__ = _format_sorter_isolado
except (ImportError, AttributeError):
    pass

# Carrega já o extrator do YouTube (o maior) para o primeiro link não pagar por isso.
try:
    from yt_dlp.extractor.youtube import YoutubeIE  # noqa: F401
except Exception:
    pass

SAIDA = sys.stdout
TRAVA_SAIDA = threading.Lock()
TRAVA_CRIAR = threading.Lock()
PARADOS = set()


def enviar(obj):
    texto = json.dumps(obj, ensure_ascii=False)
    with TRAVA_SAIDA:
        SAIDA.write(texto + "\n")
        SAIDA.flush()


class Linhas:
    """Faz o papel do stdout/stderr de um comando: cada linha vira um evento com o id dele."""
    encoding = "utf-8"

    def __init__(self, id_, canal):
        self.id, self.canal, self.resto = id_, canal, ""
        self.trava = threading.Lock()

    def write(self, s):
        with self.trava:
            self.resto += s
            while True:
                posicoes = [p for p in (self.resto.find("\n"), self.resto.find("\r")) if p >= 0]
                if not posicoes:
                    break
                i = min(posicoes)
                linha, self.resto = self.resto[:i], self.resto[i + 1:]
                if linha:
                    enviar({"id": self.id, "c": self.canal, "l": linha})
        return len(s)

    def flush(self):
        pass

    def terminar(self):
        with self.trava:
            if self.resto:
                enviar({"id": self.id, "c": self.canal, "l": self.resto})
                self.resto = ""

    def isatty(self):
        return False


def rodar(id_, args):
    codigo, erro = 1, ""
    saida, erros = Linhas(id_, "o"), Linhas(id_, "e")
    try:
        parsed = yt_dlp.parse_options(args)
        opcoes, op = parsed.ydl_opts, parsed.options
        if op.ffmpeg_location:
            FFmpegPostProcessor._ffmpeg_location.set(op.ffmpeg_location)

        def gancho(_):
            if id_ in PARADOS:
                raise DownloadCancelled("parado")

        opcoes["progress_hooks"] = list(opcoes.get("progress_hooks") or []) + [gancho]
        # O YoutubeDL guarda o stdout/stderr do momento em que é criado: troca só durante a criação.
        with TRAVA_CRIAR:
            antigos = sys.stdout, sys.stderr
            sys.stdout, sys.stderr = saida, erros
            try:
                ydl = yt_dlp.YoutubeDL(opcoes)
            finally:
                sys.stdout, sys.stderr = antigos
        with ydl:
            if op.load_info_filename is not None:
                codigo = ydl.download_with_info_file(expand_path(op.load_info_filename))
            else:
                codigo = ydl.download(parsed.urls)
    except DownloadCancelled:
        codigo, erro = 101, "parado"
    except SystemExit as e:
        codigo = e.code if isinstance(e.code, int) else 2
        erro = "" if isinstance(e.code, int) else str(e.code or "")
    except BaseException as e:  # noqa: BLE001 - qualquer falha vai para o app como texto
        codigo, erro = 1, (str(e) or e.__class__.__name__)
        traceback.print_exc()
    finally:
        saida.terminar()
        erros.terminar()
        PARADOS.discard(id_)
        enviar({"id": id_, "fim": codigo or 0, "erro": erro})


def main():
    enviar({"pronto": yt_dlp.version.__version__})
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        try:
            pedido = json.loads(linha)
        except ValueError:
            continue
        if "parar" in pedido:
            PARADOS.add(pedido["parar"])
        elif "id" in pedido:
            threading.Thread(target=rodar, args=(pedido["id"], list(pedido.get("args") or [])), daemon=True).start()


if __name__ == "__main__":
    main()
