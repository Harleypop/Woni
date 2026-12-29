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
            pystray.MenuItem("Abrir Woni", lambda *_: ao_abrir(), default=True),
            pystray.MenuItem("Sair", lambda *_: ao_sair()),
        )
        self.icone = _icone_nitido(pystray, icone_ico)("Woni", imagem, "Woni", menu)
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


def _icone_nitido(pystray, icone_ico):
    """No Windows, o pystray carrega o ícone no tamanho grande (32 px) e o relógio o encolhe, por isso
    ele saía embaçado. Aqui o .ico é lido direto no tamanho que a bandeja usa (16, 20 ou 24 px, conforme
    a escala da tela), que já vem desenhado nesse tamanho dentro do arquivo."""
    base = pystray.Icon
    if not hasattr(base, "_assert_icon_handle"):
        return base

    class IconeNitido(base):
        def _assert_icon_handle(self):
            if self._icon_handle:
                return
            try:
                import ctypes
                u32 = ctypes.windll.user32
                u32.LoadImageW.restype = ctypes.c_void_p
                u32.LoadImageW.argtypes = (ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_uint,
                                           ctypes.c_int, ctypes.c_int, ctypes.c_uint)
                lado = u32.GetSystemMetrics(49) or 16  # SM_CXSMICON
                h = u32.LoadImageW(None, icone_ico, 1, lado, lado, 0x10)  # IMAGE_ICON, LR_LOADFROMFILE
                if h:
                    self._icon_handle = h
                    return
            except Exception:  # noqa: BLE001 - se falhar, usa o jeito padrão do pystray
                pass
            super()._assert_icon_handle()

    return IconeNitido


def criar(icone_ico, ao_abrir, ao_sair):
    try:
        return Bandeja(icone_ico, ao_abrir, ao_sair)
    except Exception:  # noqa: BLE001 - sem pystray, sem área de notificação etc.
        return None
