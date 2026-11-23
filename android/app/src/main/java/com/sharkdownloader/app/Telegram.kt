package com.sharkdownloader.app

import android.text.Html
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

/**
 * Telegram (canais públicos, sem login), igual ao programa do computador:
 * - post (t.me/canal/123, inclusive álbuns): lido pela página de incorporação ?embed=1;
 * - canal inteiro (t.me/canal): últimos N posts pela página t.me/s/canal.
 * Fotos são baixadas direto; vídeos passam pelo yt-dlp (link direto do arquivo) para valerem os mesmos ajustes.
 */
object Telegram {
    const val SITE = "https://t.me"
    private val rxPost = Regex(
        """^https?://(?:www\.)?(?:t|telegram)\.me/(?:s/)?([A-Za-z0-9_]+)/(\d+)(?:/(\d+))?(?:/(\d+))?/?([?#].*)?$""",
        RegexOption.IGNORE_CASE)
    private val rxCanal = Regex(
        """^https?://(?:www\.)?(?:t|telegram)\.me/(?:s/)?([A-Za-z][A-Za-z0-9_]{3,})/?(?:[?#].*)?$""",
        RegexOption.IGNORE_CASE)
    private val reservados = setOf("joinchat", "addstickers", "addemoji", "addlist", "addtheme", "share", "proxy",
        "socks", "login", "setlanguage", "boost", "contact", "invoice", "confirmphone", "iv", "nft", "giftcode")
    private const val NAVEGADOR =
        "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36"

    class Erro(msg: String) : Exception(msg)

    data class Item(val tipo: String, val id: String, val url: String?, val capa: String? = null) {
        val foto get() = tipo == "foto"
        val miniatura get() = capa ?: if (foto) url else null
    }

    /** O que baixar: título do arquivo, item, id único para o nome. */
    data class Entrada(val titulo: String, val item: Item, val chave: String)

    fun canal(url: String): String? =
        rxCanal.matchEntire(url.trim())?.groupValues?.get(1)?.takeIf { it.lowercase() !in reservados }

    fun eh(url: String) = rxPost.matches(url.trim()) || canal(url) != null

    /** Lê o link e devolve o título da tarefa e a lista do que baixar (no modo escolhido). */
    fun listar(url: String, modo: String, quantos: Int, parar: () -> Boolean): Pair<String, List<Entrada>> {
        canal(url)?.let { return listarCanal(it, modo, quantos, parar) }
        val m = rxPost.matchEntire(url.trim()) ?: throw Erro("Link do Telegram inválido.")
        val canal = m.groupValues[1]
        val numeros = listOf(m.groupValues[2], m.groupValues[3], m.groupValues[4]).filter { it.isNotEmpty() }
        if (canal.lowercase() == "c")
            throw Erro("Esse link é de um canal ou grupo privado. No celular, por enquanto, só dá para baixar de " +
                "canais públicos (no computador dá, entrando com a conta do Telegram).")
        val msgId = numeros.last()
        val soUm = "single" in m.groupValues[5]
        val html = baixarTexto("$SITE/$canal/${numeros.joinToString("/")}?embed=1&mode=tme")
        val (autor, texto, todos) = lerPost(html, canal, msgId)
        var itens = todos
        if (soUm && itens.any { it.id == msgId }) itens = itens.filter { it.id == msgId }
        val titulo = tituloPost(texto, autor.ifEmpty { canal }, msgId)
        val grandes = itens.any { it.url == null }
        itens = itens.filter { it.url != null }
        val soFotos = itens.isNotEmpty() && itens.all { it.foto }
        if (modo != "auto") itens = itens.filter { !it.foto }
        if (itens.isEmpty()) throw Erro(when {
            grandes -> "Esse vídeo é grande demais para a versão web do Telegram. No celular ainda não dá para " +
                "baixar com a conta; no computador dá, em Ajustes > Telegram."
            soFotos -> "Esse post só tem fotos. Escolha o modo Auto para baixá-las."
            else -> "Esse post do Telegram não tem foto nem vídeo."
        })
        return titulo to chaves(canal, itens.map { titulo to it })
    }

    private fun listarCanal(canal: String, modo: String, quantos: Int, parar: () -> Boolean): Pair<String, List<Entrada>> {
        val posts = java.util.TreeMap<Int, Triple<String, String, List<Item>>>(Comparator.reverseOrder())
        var nome = ""
        var antes: Int? = null
        for (pagina in 0 until 60) {
            if (parar()) throw InterruptedException("parado")
            val html = baixarTexto("$SITE/s/$canal" + (antes?.let { "?before=$it" } ?: ""))
            if (nome.isEmpty()) nome = limpo(porClasse("tgme_channel_info_header_title", html))
            val ids = mutableListOf<Int>()
            for (bloco in html.split(Regex("""(?=<div class="tgme_widget_message_wrap)""")).drop(1)) {
                val pid = Regex("""data-post="[^"/]+/(\d+)"""").find(bloco)?.groupValues?.get(1)?.toInt() ?: continue
                ids.add(pid)
                val (autor, texto, lidos) = try { lerPost(bloco, canal, pid.toString()) } catch (_: Erro) { continue }
                val itens = lidos.filter { it.url != null && (modo == "auto" || !it.foto) }
                if (itens.isNotEmpty()) posts[pid] = Triple(autor, texto, itens)
            }
            val menor = ids.minOrNull()
            if (menor == null) {
                if (pagina == 0) throw Erro("Esse link não é de um canal público do Telegram (ou o canal não deixa " +
                    "ver as mensagens na web).")
                break
            }
            if (posts.size >= quantos || (antes != null && menor >= antes) || menor <= 1) break
            antes = menor
        }
        val escolhidos = posts.entries.take(quantos)
        if (nome.isEmpty()) nome = canal
        if (escolhidos.isEmpty())
            throw Erro("Não achei posts com " + (if (modo != "auto") "vídeo" else "foto ou vídeo") + " nesse canal.")
        val pares = escolhidos.flatMap { (pid, p) -> p.third.map { tituloPost(p.second, nome, pid.toString()) to it } }
        return "$nome · últimos ${escolhidos.size} posts" to chaves(canal, pares)
    }

    private fun chaves(canal: String, pares: List<Pair<String, Item>>): List<Entrada> {
        val vistas = mutableMapOf<String, Int>()
        return pares.map { (titulo, item) ->
            var chave = "$canal-${item.id}"
            val n = (vistas[chave] ?: 0) + 1
            vistas[chave] = n
            if (n > 1) chave += "-$n"
            Entrada(titulo, item, chave)
        }
    }

    /** Página de incorporação de um post (ou um bloco da página do canal): autor, texto e itens. */
    fun lerPost(html: String, canal: String, msgId: String): Triple<String, String, List<Item>> {
        if ("tgme_widget_message_error" in html) {
            val erro = limpo(porClasse("tgme_widget_message_error", html))
            if ("not found" in erro.lowercase())
                throw Erro("Post do Telegram não encontrado: o link está errado, o post foi apagado ou o canal é privado.")
            throw Erro("O Telegram não mostrou esse post: $erro")
        }
        val autor = limpo(porClasse("tgme_widget_message_owner_name", html))
        val texto = limpo(porClasse("tgme_widget_message_text", html))
        val itens = mutableListOf<Item>()
        val vistos = mutableSetOf<String>()
        for (m in Regex("""<a\s+class="tgme_widget_message_(photo_wrap|video_player)\b[^"]*"[^>]*>""").findAll(html)) {
            val tag = m.value
            val itemId = Regex("""href="[^"]*?/(\d+)(?:\?[^"]*)?"""").find(tag)?.groupValues?.get(1) ?: msgId
            var item = if (m.groupValues[1] == "photo_wrap") {
                Item("foto", itemId, Regex("""background-image:url\('([^']+)'\)""").find(tag)?.groupValues?.get(1))
            } else {
                val fim = html.indexOf("</a>", m.range.last + 1)
                val corpo = html.substring(m.range.last + 1, if (fim != -1) fim else html.length)
                Item("video", itemId, Regex("""<video[^>]+src="([^"]+)"""").find(corpo)?.groupValues?.get(1),
                    Regex("""tgme_widget_message_video_thumb"[^>]*background-image:url\('([^']+)'\)""")
                        .find(corpo)?.groupValues?.get(1)?.let(::absoluto))
            }
            val endereco = item.url?.let(::absoluto)
            item = item.copy(url = endereco)
            if (endereco != null && !vistos.add(endereco)) continue
            if (item.foto && item.url == null) continue
            itens.add(item)
        }
        // Vídeos redondos e outros <video> fora do player normal.
        for (m in Regex("""<video[^>]+src="([^"]+)"""").findAll(html)) {
            val u = absoluto(m.groupValues[1])
            if (vistos.add(u)) itens.add(Item("video", msgId, u))
        }
        return Triple(autor, texto, itens)
    }

    private fun absoluto(u: String): String {
        val s = u.replace("&amp;", "&")
        return if (s.startsWith("//")) "https:$s" else s
    }

    private fun tituloPost(texto: String, nome: String, id: String): String =
        texto.split(Regex("""\s+""")).joinToString(" ").trim().take(100).trimEnd().ifEmpty { "$nome $id" }

    /** Conteúdo do primeiro elemento com essa classe (respeita elementos aninhados com a mesma tag). */
    private fun porClasse(classe: String, html: String): String {
        val m = Regex("""<(\w+)\b[^>]*\bclass="(?:[^"]*\s)?${Regex.escape(classe)}(?:\s[^"]*)?"[^>]*>""").find(html)
            ?: return ""
        val tag = m.groupValues[1]
        val rx = Regex("""<(/?)$tag\b[^>]*>""", RegexOption.IGNORE_CASE)
        var profundidade = 1
        var i = m.range.last + 1
        while (true) {
            val n = rx.find(html, i) ?: return html.substring(m.range.last + 1)
            if (n.groupValues[1].isEmpty()) profundidade++ else profundidade--
            if (profundidade == 0) return html.substring(m.range.last + 1, n.range.first)
            i = n.range.last + 1
        }
    }

    private fun limpo(html: String): String {
        if (html.isEmpty()) return ""
        @Suppress("DEPRECATION")
        val texto = Html.fromHtml(html.replace(Regex("""<br\s*/?>""", RegexOption.IGNORE_CASE), " ")).toString()
        return texto.split(Regex("""\s+""")).joinToString(" ").trim()
    }

    private fun abrir(url: String): HttpURLConnection =
        (URL(url).openConnection() as HttpURLConnection).apply {
            connectTimeout = 20000; readTimeout = 30000
            setRequestProperty("User-Agent", NAVEGADOR)
            setRequestProperty("Accept-Language", "pt-BR,pt;q=0.9,en;q=0.8")
        }

    private fun baixarTexto(url: String): String {
        val c = abrir(url)
        try {
            if (c.responseCode >= 400) throw Erro("O Telegram respondeu com erro ${c.responseCode}. Tente de novo mais tarde.")
            return c.inputStream.bufferedReader().readText()
        } finally {
            c.disconnect()
        }
    }

    /** Baixa uma foto direto (sem conversão). */
    fun baixarFoto(url: String, destino: File, parar: () -> Boolean) {
        val c = abrir(url)
        try {
            if (c.responseCode >= 400) throw Erro("Não deu para baixar a foto (erro ${c.responseCode}).")
            c.inputStream.use { entrada ->
                destino.outputStream().use { saida ->
                    val buf = ByteArray(64 * 1024)
                    while (true) {
                        if (parar()) throw InterruptedException("parado")
                        val n = entrada.read(buf)
                        if (n < 0) break
                        saida.write(buf, 0, n)
                    }
                }
            }
        } finally {
            c.disconnect()
        }
    }

    /** Nome de arquivo seguro (sem os caracteres que o Android/Windows recusam). */
    fun nomeSeguro(texto: String): String =
        texto.replace(Regex("""[\\/:*?"<>|\u0000-\u001f]"""), "_").trim().trim('.').take(120).ifEmpty { "telegram" }
}
