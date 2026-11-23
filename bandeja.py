"""Ícone perto do relógio (bandeja do Windows) e avisos de download concluído.

Usa o pystray. Se ele não estiver disponível (ou não houver área de notificação), o programa segue sem ícone.
"""
import threading


class Bandeja:
    def __init__(self, icone_ico, ao_abrir, ao_sair):
        import pystray
        from PIL import Image

        self._pystray = pystray
        imagem = Image.open(icone_ico)
        menu = pystray.Menu(
            pystray.MenuItem("Abrir Shark Downloader", lambda *_: ao_abrir(), default=True),
            pystray.MenuItem("Sair", lambda *_: ao_sair()),
        )
        self.icone = pystray.Icon("SharkDownloader", imagem, "Shark Downloader", menu)
        self._trava = threading.Lock()
        # run_detached deixa o ícone rodando sem travar a janela (o laço da janela fica na thread principal).
        self.icone.run_detached()

    def notificar(self, titulo, mensagem):
        with self._trava:
            try:
                self.icone.notify(mensagem[:250], titulo[:60])
            except Exception:  # noqa: BLE001 - aviso é um extra; nunca derruba o download
                pass

    def dica(self, texto):
        try:
            self.icone.title = texto[:120]
        except Exception:  # noqa: BLE001
            pass

    def parar(self):
        try:
            self.icone.stop()
        except Exception:  # noqa: BLE001
            pass


def criar(icone_ico, ao_abrir, ao_sair):
    try:
        return Bandeja(icone_ico, ao_abrir, ao_sair)
    except Exception:  # noqa: BLE001 - sem pystray, sem área de notificação etc.
        return None
