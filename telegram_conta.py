"""Login com a conta do Telegram (Telethon) para baixar de canais e grupos privados.

O Telethon é assíncrono; aqui ele roda num loop próprio, numa thread separada, e o resto do
programa chama as funções de forma síncrona. A sessão fica em PASTA_DADOS/telegram.session.
"""
import asyncio
import json
import os
import threading


class Cancelado(Exception):
    pass


class ErroConta(Exception):
    """Erro já explicado em português."""


def _nome_usuario(eu):
    nome = " ".join(x for x in (getattr(eu, "first_name", None), getattr(eu, "last_name", None)) if x)
    if getattr(eu, "username", None):
        nome = f"{nome} (@{eu.username})" if nome else "@" + eu.username
    return nome or str(getattr(eu, "phone", "") or "")


def _extensao(msg):
    from telethon.utils import get_extension
    ext = get_extension(msg.media) or ""
    return ext.lower()


def tipo_midia(msg):
    """'foto', 'video' ou None (mensagem sem foto/vídeo)."""
    if msg is None or not getattr(msg, "media", None):
        return None
    if getattr(msg, "photo", None):
        return "foto"
    if getattr(msg, "video", None) or getattr(msg, "gif", None) or getattr(msg, "video_note", None):
        return "video"
    doc = getattr(msg, "document", None)
    mime = (getattr(doc, "mime_type", "") or "") if doc else ""
    if mime.startswith("image/"):
        return "foto"
    if mime.startswith("video/"):
        return "video"
    return None


class ContaTelegram:
    def __init__(self, pasta):
        self.pasta = pasta
        self.arq_cfg = os.path.join(pasta, "telegram.json")
        self.arq_sessao = os.path.join(pasta, "telegram")  # o Telethon acrescenta .session
        self._loop = None
        self._trava = threading.Lock()
        self._cliente = None
        self._telefone = None
        self._hash_codigo = None
        self._nome = None
        self._precisa_senha = False

    # ------------------------------------------------ infraestrutura
    def _rodar(self, coro, timeout=60):
        with self._trava:
            if self._loop is None:
                self._loop = asyncio.new_event_loop()
                threading.Thread(target=self._loop.run_forever, daemon=True, name="telegram").start()
        fut = asyncio.run_coroutine_threadsafe(coro, self._loop)
        return fut.result(timeout)

    def _cfg(self):
        try:
            with open(self.arq_cfg, encoding="utf-8") as f:
                d = json.load(f)
            return int(d["api_id"]), str(d["api_hash"])
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def tem_sessao(self):
        return self._cfg() is not None and os.path.exists(self.arq_sessao + ".session")

    def logado(self):
        """Sessão salva e autorizada (o nome fica em cache depois da primeira consulta)."""
        return self.tem_sessao() and bool(self.status().get("conectado"))

    async def _obter_cliente(self):
        from telethon import TelegramClient
        if self._cliente is None:
            cfg = self._cfg()
            if not cfg:
                raise ErroConta("Entre na sua conta do Telegram em Ajustes > Telegram.")
            self._cliente = TelegramClient(self.arq_sessao, cfg[0], cfg[1],
                                           device_model="Shark Downloader", app_version="1.3")
        if not self._cliente.is_connected():
            await self._cliente.connect()
        return self._cliente

    async def _descartar_cliente(self):
        if self._cliente is not None:
            try:
                await self._cliente.disconnect()
            except Exception:  # noqa: BLE001
                pass
        self._cliente = None

    # ------------------------------------------------ login
    def status(self):
        if not self.tem_sessao():
            return {"conectado": False, "configurado": self._cfg() is not None}
        if self._nome:
            return {"conectado": True, "nome": self._nome, "configurado": True}

        async def _s():
            c = await self._obter_cliente()
            if not await c.is_user_authorized():
                return None
            return _nome_usuario(await c.get_me())
        try:
            self._nome = self._rodar(_s(), 20)
        except Exception as e:  # noqa: BLE001 - sem internet, por exemplo
            return {"conectado": False, "configurado": True, "erro": str(e)}
        return {"conectado": bool(self._nome), "nome": self._nome, "configurado": True}

    def enviar_codigo(self, api_id, api_hash, telefone):
        from telethon import errors
        try:
            api_id = int(str(api_id).strip())
        except ValueError:
            raise ErroConta("O api_id é um número. Copie de my.telegram.org > API development tools.")
        api_hash = str(api_hash).strip()
        telefone = "".join(ch for ch in str(telefone) if ch.isdigit() or ch == "+")
        if len(api_hash) != 32:
            raise ErroConta("O api_hash tem 32 letras e números. Copie de my.telegram.org > API development tools.")
        if not telefone.startswith("+"):
            telefone = "+" + telefone
        if len(telefone) < 8:
            raise ErroConta("Digite o telefone com o código do país, por exemplo +55 11 91234-5678.")

        os.makedirs(self.pasta, exist_ok=True)
        if self._cfg() != (api_id, api_hash):
            self._rodar(self._descartar_cliente())
            with open(self.arq_cfg, "w", encoding="utf-8") as f:
                json.dump({"api_id": api_id, "api_hash": api_hash}, f)

        async def _e():
            c = await self._obter_cliente()
            return await c.send_code_request(telefone)
        try:
            enviado = self._rodar(_e(), 60)
        except errors.ApiIdInvalidError:
            raise ErroConta("O Telegram recusou o api_id/api_hash. Confira os dois em my.telegram.org.")
        except errors.PhoneNumberInvalidError:
            raise ErroConta("Telefone inválido. Use o código do país, por exemplo +55 11 91234-5678.")
        except errors.FloodWaitError as e:
            raise ErroConta(f"O Telegram pediu para esperar {e.seconds} segundos antes de tentar de novo.")
        self._telefone, self._hash_codigo, self._precisa_senha = telefone, enviado.phone_code_hash, False
        return {"ok": True}

    def entrar(self, codigo=None, senha=None):
        from telethon import errors

        async def _e():
            c = await self._obter_cliente()
            if not self._precisa_senha:
                try:
                    await c.sign_in(self._telefone, str(codigo).strip().replace(" ", ""),
                                    phone_code_hash=self._hash_codigo)
                except errors.SessionPasswordNeededError:
                    self._precisa_senha = True
            if self._precisa_senha:
                if not senha:
                    return None
                await c.sign_in(password=senha)
                self._precisa_senha = False
            return _nome_usuario(await c.get_me())
        if not self._precisa_senha and not codigo:
            raise ErroConta("Digite o código que o Telegram mandou.")
        if not self._hash_codigo:
            raise ErroConta("Peça o código primeiro.")
        try:
            nome = self._rodar(_e(), 60)
        except errors.PhoneCodeInvalidError:
            raise ErroConta("Código errado. Confira o código que chegou no Telegram.")
        except errors.PhoneCodeExpiredError:
            raise ErroConta("Esse código expirou. Peça outro.")
        except errors.PasswordHashInvalidError:
            raise ErroConta("Senha da verificação em duas etapas errada.")
        if nome is None:
            return {"precisaSenha": True}
        self._nome = nome
        return {"conectado": True, "nome": nome}

    def sair(self):
        async def _s():
            try:
                c = await self._obter_cliente()
                if await c.is_user_authorized():
                    await c.log_out()
            finally:
                await self._descartar_cliente()
        try:
            self._rodar(_s(), 30)
        except Exception:  # noqa: BLE001 - sem internet: apaga a sessão local mesmo assim
            self._rodar(self._descartar_cliente())
        for arq in (self.arq_sessao + ".session", self.arq_sessao + ".session-journal"):
            try:
                os.remove(arq)
            except OSError:
                pass
        self._nome = self._telefone = self._hash_codigo = None
        return {"conectado": False, "configurado": self._cfg() is not None}

    # ------------------------------------------------ download
    async def _entidade(self, c, canal, chat_id):
        from telethon.tl.types import PeerChannel
        alvo = PeerChannel(int(chat_id)) if canal.lower() == "c" else canal
        try:
            return await c.get_entity(alvo)
        except ValueError:
            # Sessão nova ainda não conhece o canal: carrega a lista de conversas e tenta de novo.
            await c.get_dialogs()
            try:
                return await c.get_entity(alvo)
            except ValueError:
                raise ErroConta("Sua conta não tem acesso a esse canal ou grupo. Entre nele pelo Telegram e tente de novo.")

    def listar_post(self, canal, chat_id, msg_id, so_um):
        """Devolve (titulo, autor, mensagens com foto/vídeo do post ou do álbum)."""
        async def _l():
            c = await self._obter_cliente()
            if not await c.is_user_authorized():
                raise ErroConta("A sessão do Telegram expirou. Entre de novo em Ajustes > Telegram.")
            ent = await self._entidade(c, canal, chat_id)
            msg = await c.get_messages(ent, ids=int(msg_id))
            if msg is None:
                raise ErroConta("Post do Telegram não encontrado: foi apagado ou sua conta não tem acesso.")
            msgs = [msg]
            if msg.grouped_id and not so_um:
                vizinhas = await c.get_messages(ent, ids=list(range(int(msg_id) - 10, int(msg_id) + 11)))
                msgs = sorted((m for m in vizinhas if m is not None and m.grouped_id == msg.grouped_id),
                              key=lambda m: m.id)
            texto = next((m.message for m in msgs if m.message), "") or ""
            autor = getattr(ent, "title", None) or _nome_usuario(ent)
            return texto, autor, [m for m in msgs if tipo_midia(m)]
        return self._rodar(_l(), 120)

    def listar_canal(self, canal, quantos, so_video=False):
        """Últimos `quantos` posts com foto/vídeo do canal (um álbum conta como um post), do mais novo ao mais antigo.
        Devolve (nome do canal, mensagens)."""
        async def _l():
            c = await self._obter_cliente()
            if not await c.is_user_authorized():
                raise ErroConta("A sessão do Telegram expirou. Entre de novo em Ajustes > Telegram.")
            ent = await self._entidade(c, canal, None)
            msgs, posts = [], set()
            textos = {}
            async for m in c.iter_messages(ent, limit=max(quantos * 20, 200)):
                if m.grouped_id and m.message:
                    textos[m.grouped_id] = m.message
                t = tipo_midia(m)
                if not t or (so_video and t != "video"):
                    continue
                chave = m.grouped_id or ("m", m.id)
                if chave not in posts:
                    if len(posts) >= quantos:
                        break
                    posts.add(chave)
                msgs.append(m)
            for m in msgs:  # num álbum, o texto fica numa só das mensagens
                if not m.message and m.grouped_id in textos:
                    m.message = textos[m.grouped_id]
            return getattr(ent, "title", None) or _nome_usuario(ent), msgs
        return self._rodar(_l(), 300)

    def baixar_midia(self, msg, pasta, progresso, parar):
        """Baixa a foto/vídeo de uma mensagem para a pasta e devolve o caminho."""
        def cb(atual, total):
            if parar():
                raise Cancelado()
            progresso(atual, total)

        async def _b():
            c = await self._obter_cliente()
            return await c.download_media(msg, file=os.path.join(pasta, f"{msg.id}{_extensao(msg)}"),
                                          progress_callback=cb)
        return self._rodar(_b(), None)

