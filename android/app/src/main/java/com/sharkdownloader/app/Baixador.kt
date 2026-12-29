package com.sharkdownloader.app

import android.content.Context
import android.util.Log
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONObject
import java.io.File

/** Erro já explicado em português (vai direto para a lista). */
class ErroExplicado(msg: String) : Exception(msg)

/**
 * Baixa uma tarefa: monta as opções do yt-dlp, roda, trata mudo/GIF/Telegram e publica em Download/Woni.
 * Mesmas regras do programa do computador (baixador.py, montar_opcoes).
 */
class Baixador(private val context: Context, private val t: Tarefa) {

    private val alturas = mapOf("8k" to 4320, "4k" to 2160, "1440" to 1440, "1080" to 1080, "720" to 720,
        "480" to 480, "360" to 360, "240" to 240, "144" to 144)
    private val codecs = mapOf("h264" to "vcodec:h264", "av1" to "vcodec:av01", "vp9" to "vcodec:vp9")
    private val idiomas = mapOf("pt" to "pt.*", "en" to "en.*", "es" to "es.*", "pt+en" to "pt.*,en.*",
        "todos" to "all,-live_chat")
    private val legendasSoltas = setOf("srt", "vtt", "ass", "ssa", "lrc")

    private val rxProgresso = Regex("""\[download]\s+[\d.]+%\s+of\s+~?\s*([\d.]+\s*\w+)(?:\s+at\s+([\d.]+\s*\w+/s))?""")
    private val rxDestino = Regex("""\[download] Destination: (.+)$""")
    private val rxItem = Regex("""\[download] Downloading (?:item|video) (\d+) of (\d+)""")
    private val processos = listOf("[Merger]", "[ExtractAudio]", "[VideoRemuxer]", "[FixupM3u8]", "[EmbedSubtitle]",
        "[EmbedThumbnail]", "[Metadata]", "[ThumbnailsConvertor]", "[SubtitlesConvertor]")

    fun rodar() {
        if (t.parar) { t.estado = "parado"; return }
        val pasta = File(context.getExternalFilesDir(null) ?: context.filesDir, "baixando/${t.id}")
        try {
            Motor.esperar()
            pasta.deleteRecursively()
            pasta.mkdirs()
            val resultado = File(pasta, ".resultado.txt")
            val infoArq = File(pasta, ".info.txt")
            val fotos = mutableListOf<File>()
            if (Telegram.eh(t.url)) telegram(pasta, resultado, infoArq, fotos)
            else executar(montar(t.url, File(pasta, "%(title).150B${sufixo()} [%(id)s].%(ext)s"), resultado, infoArq,
                telegram = false), infoArq, "")

            synchronized(t) { t.estado = "processando"; t.velocidade = null; t.eta = null }
            val finais = if (resultado.exists()) resultado.readLines().filter { it.isNotBlank() }.distinct() else emptyList()
            for (linha in finais) {
                val campos = linha.split('\t')
                val arquivo = File(campos[0])
                if (arquivo.exists()) publicar(posProcessar(arquivo, campos))
            }
            fotos.filter { it.exists() }.forEach { publicar(it) }
            // Legendas em arquivo separado (.srt) ficam soltas na pasta.
            pasta.listFiles()?.filter { it.isFile && it.extension.lowercase() in legendasSoltas }
                ?.sortedBy { it.name }?.forEach { publicar(it) }
            synchronized(t) {
                if (t.arquivos.isEmpty()) { t.estado = "erro"; t.erro = "Nenhum arquivo foi salvo." }
                else { t.estado = "ok"; t.porcentagem = 100f; t.parte = "" }
            }
        } catch (e: Throwable) {
            synchronized(t) {
                t.velocidade = null; t.eta = null
                when {
                    t.parar -> t.estado = "parado"
                    e is ErroExplicado || e is Telegram.Erro -> { t.estado = "erro"; t.erro = e.message; t.detalhe = null }
                    else -> {
                        val msg = Erros.limpar(e.message ?: e.javaClass.simpleName)
                        val texto = Erros.explicar(msg)
                        t.estado = "erro"; t.erro = texto; t.detalhe = if (texto != msg) msg else null
                        Log.w("Baixador", "falhou: $msg", e)
                    }
                }
            }
        } finally {
            pasta.deleteRecursively()
        }
    }

    private fun publicar(arquivo: File) {
        val uri = Publicador.salvar(context, arquivo)
        synchronized(t) {
            t.arquivos.add(arquivo.name); t.uris.add(uri.toString())
            t.tamanho = (t.tamanho ?: 0L) + arquivo.length()
        }
        arquivo.delete()
    }

    private fun executar(req: YoutubeDLRequest, infoArq: File, parteFixa: String) {
        var item = ""
        YoutubeDL.getInstance().execute(req, t.id) { progresso: Float, eta: Long, linha: String ->
            synchronized(t) {
                rxItem.find(linha)?.let { item = "${it.groupValues[1]} de ${it.groupValues[2]}" }
                rxDestino.find(linha)?.let { m ->
                    lerInfo(infoArq)
                    if (!t.tituloFixo && t.titulo == t.url) {
                        val nome = File(m.groupValues[1].trim()).name
                        t.titulo = nome.substringBeforeLast('.').replace(Regex("""\s*\[[^\]]+]$"""), "")
                    }
                }
                rxProgresso.find(linha)?.let { m ->
                    t.tamanhoTexto = m.groupValues[1].replace(" ", "")
                    t.velocidade = m.groupValues[2].ifEmpty { null }
                }
                if (progresso >= 0) {
                    t.estado = "baixando"; t.porcentagem = progresso; t.eta = if (eta >= 0) eta else null
                } else if (linha.startsWith("[download]") && t.estado == "fila") {
                    t.estado = "baixando" // trecho: o ffmpeg baixa sem mostrar porcentagem
                }
                if (processos.any { linha.startsWith(it) }) {
                    t.estado = "processando"; t.velocidade = null; t.eta = null
                }
                t.parte = listOf(parteFixa, item).filter { it.isNotEmpty() }.joinToString(" · ")
            }
        }
    }

    /** Título e miniatura do vídeo atual (o yt-dlp escreve uma linha JSON por vídeo antes de baixar). */
    private fun lerInfo(infoArq: File) {
        try {
            val linha = infoArq.takeIf { it.exists() }?.readLines()?.lastOrNull { it.startsWith("{") } ?: return
            val info = JSONObject(linha)
            if (!t.tituloFixo) info.optString("title").takeIf { it.isNotEmpty() && !info.isNull("title") }?.let { t.titulo = it }
            if (t.miniatura == null) t.miniatura = Formatos.miniatura(info)
        } catch (_: Exception) {
        }
    }

    // ---------------------------------------------------------------- trecho

    private fun segundos(v: String?): Double? {
        if (v.isNullOrBlank() || v == "null") return null
        var total = 0.0
        for (p in v.trim().replace(",", ".").split(":")) {
            total = total * 60 + (if (p.isEmpty()) 0.0 else p.toDoubleOrNull()
                ?: throw ErroExplicado("Tempo inválido: $v. Use minutos:segundos, por exemplo 1:20."))
        }
        return total
    }

    private fun rotulo(s: Double): String {
        val n = s.toInt(); val h = n / 3600; val m = n % 3600 / 60; val ss = n % 60
        return if (h > 0) "${h}h%02dm%02ds".format(m, ss) else "${m}m%02ds".format(ss)
    }

    private val corte: Pair<Double?, Double?> by lazy {
        val c = t.ajustes.optJSONObject("corte")
        val inicio = segundos(c?.optString("inicio")); val fim = segundos(c?.optString("fim"))
        if (inicio != null && fim != null && fim <= inicio) throw ErroExplicado("O fim do trecho precisa vir depois do início.")
        inicio to fim
    }

    private fun sufixo(): String {
        var s = when (t.modo) { "mudo" -> " (mudo)"; "gif" -> " (gif)"; else -> "" }
        val (inicio, fim) = corte
        if (inicio != null || fim != null) s += " (trecho ${rotulo(inicio ?: 0.0)}-${fim?.let { rotulo(it) } ?: "fim"})"
        return s
    }

    // ---------------------------------------------------------------- opções do yt-dlp

    private fun montar(url: String, modelo: File, resultado: File, infoArq: File, telegram: Boolean): YoutubeDLRequest {
        val aj = t.ajustes
        val req = YoutubeDLRequest(url)
        req.addOption("-o", modelo.absolutePath)
        req.addOption("--windows-filenames")
        req.addOption("--no-mtime")
        req.addOption("--newline")
        req.addOption(if (aj.optBoolean("playlist", false)) "--yes-playlist" else "--no-playlist")
        req.addCommands(listOf("--print-to-file",
            "after_move:%(filepath)s\t%(extractor_key)s\t%(duration)s\t%(acodec)s", resultado.absolutePath))
        req.addCommands(listOf("--print-to-file", "video:%(.{title,thumbnail,id,extractor_key})j", infoArq.absolutePath))

        aj.optString("limite", "0").toIntOrNull()?.takeIf { it > 0 }?.let { req.addOption("-r", "${it}K") } // KB/s
        aj.optString("playlistMax", "0").toIntOrNull()?.takeIf { it > 0 }?.let { req.addOption("--playlist-end", it.toString()) }
        val (inicio, fim) = corte
        if (inicio != null || fim != null) {
            req.addOption("--download-sections", "*${inicio ?: 0.0}-${fim?.toString() ?: "inf"}")
            req.addOption("--force-keyframes-at-cuts") // corte no segundo exato (reconverte as pontas)
        }

        val formato = aj.optString("formato", "auto")
        var codec = aj.optString("codec", "h264")
        if (formato == "webm" && codec == "h264") codec = "vp9" // webm não aceita h264

        if (t.modo == "auto" || t.modo == "mudo" || t.modo == "gif") {
            val ordem = mutableListOf<String>()
            // GIF sai com até 480 px: baixar 720p basta e economiza dados.
            (if (t.modo == "gif") "720" else alturas[aj.optString("qualidade", "1080")])?.let { ordem.add("res:$it") }
            ordem.add(codecs[codec] ?: "vcodec:h264")
            if (codec == "h264") ordem.add("acodec:aac")
            req.addOption("-S", ordem.joinToString(","))
        }
        var f = when (t.modo) {
            "audio" -> "ba/b"
            "mudo", "gif" -> "bv*/b"
            else -> if (telegram) "b" else "bv*+ba/b" // o Telegram entrega um arquivo só, com vídeo e áudio
        }
        val escolhido = aj.optString("formatoEscolhido") // qualidade escolhida na lista do link
        if (!telegram && escolhido.isNotEmpty() && !aj.isNull("formatoEscolhido"))
            f = if (t.modo == "audio") escolhido else "$escolhido/$f"
        req.addOption("-f", f)
        when (t.modo) {
            "auto" -> {
                if (formato == "auto") req.addOption("--merge-output-format", "mp4/mkv")
                else { req.addOption("--merge-output-format", formato); req.addOption("--remux-video", formato) }
            }
            "audio" -> {
                req.addOption("-x")
                val af = aj.optString("audioFormato", "mp3")
                req.addOption("--audio-format", when (af) { "melhor" -> "best"; "ogg" -> "vorbis"; else -> af })
                req.addOption("--audio-quality", aj.optString("bitrate", "320").trimEnd('k') + "K")
                if (aj.optBoolean("capaAudio", true)) {
                    req.addOption("--embed-metadata")
                    // Capa: mp3 e m4a (o ffmpeg do celular coloca; opus/ogg precisariam do mutagen).
                    if (af == "mp3" || af == "m4a") {
                        req.addOption("--embed-thumbnail")
                        req.addCommands(listOf("-o", "pl_thumbnail:"))
                    }
                }
            }
        }

        val legendas = aj.optString("legendas", "nao")
        if (!telegram && t.modo != "audio" && t.modo != "gif" && (legendas == "arquivo" || legendas == "embutir")) {
            val idioma = aj.optString("legendasIdioma", "pt")
            req.addOption("--write-subs")
            req.addOption("--sub-langs", idiomas[idioma] ?: "$idioma.*")
            // Automáticas em "todos" seriam dezenas de traduções (e o YouTube bloqueia).
            if (aj.optBoolean("legendasAuto", true) && idioma != "todos") req.addOption("--write-auto-subs")
            if (legendas == "embutir") req.addOption("--embed-subs") else req.addOption("--convert-subs", "srt")
        }
        return req
    }

    // ---------------------------------------------------------------- Telegram

    private fun telegram(pasta: File, resultado: File, infoArq: File, fotos: MutableList<File>) {
        val quantos = t.ajustes.optString("telegramQuantos", "20").toIntOrNull()?.coerceIn(1, 1000) ?: 20
        synchronized(t) { t.estado = "baixando"; t.parte = "lendo o Telegram" }
        val (titulo, entradas) = Telegram.listar(t.url, t.modo, quantos) { t.parar }
        synchronized(t) {
            t.titulo = titulo; t.tituloFixo = true
            if (t.miniatura == null) t.miniatura = entradas.firstNotNullOfOrNull { it.item.miniatura }
        }
        var primeiroErro: Throwable? = null
        for ((i, e) in entradas.withIndex()) {
            if (t.parar) throw InterruptedException("parado")
            val parte = if (entradas.size > 1) "${i + 1} de ${entradas.size}" else ""
            synchronized(t) { t.estado = "baixando"; t.porcentagem = 0f; t.parte = parte; t.velocidade = null }
            val nome = Telegram.nomeSeguro(e.titulo) + " [${e.chave}]"
            try {
                if (e.item.foto) {
                    val destino = File(pasta, "$nome.jpg")
                    Telegram.baixarFoto(e.item.url!!, destino) { t.parar }
                    fotos.add(destino)
                } else {
                    val modelo = File(pasta, (nome + sufixo()).replace("%", "%%") + ".%(ext)s")
                    executar(montar(e.item.url!!, modelo, resultado, infoArq, telegram = true), infoArq, parte)
                }
            } catch (x: Throwable) {
                if (t.parar) throw x
                Log.w("Baixador", "item do Telegram falhou", x)
                if (primeiroErro == null) primeiroErro = x
            }
        }
        val algum = fotos.isNotEmpty() || resultado.exists()
        primeiroErro?.let { if (!algum) throw it }
    }

    // ---------------------------------------------------------------- depois do download

    private val GIF_MAX_SEGUNDOS = 30

    private fun posProcessar(arquivo: File, campos: List<String>): File {
        if (t.modo == "mudo") {
            val formato = t.ajustes.optString("formato", "auto")
            val ext = if (formato in listOf("mp4", "webm", "mkv")) formato else arquivo.extension
            val destino = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".sem-audio.$ext")
            Ffmpeg.rodar(context, listOf("-y", "-v", "error", "-i", arquivo.absolutePath, "-map", "0:v", "-map", "0:s?",
                "-c", "copy", "-an", destino.absolutePath))
            val final = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".$ext")
            arquivo.delete()
            destino.renameTo(final)
            return final
        }
        if (t.modo == "gif") {
            // Sem trecho escolhido, só os primeiros 30 s viram GIF (um GIF longo fica enorme).
            val (inicio, fim) = corte
            val limite = if (inicio == null && fim == null) listOf("-t", GIF_MAX_SEGUNDOS.toString()) else emptyList()
            val gif = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".gif")
            Ffmpeg.rodar(context, listOf("-y", "-v", "error", "-i", arquivo.absolutePath) + limite + listOf("-vf",
                "fps=15,scale='min(480,iw)':-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=5",
                "-an", "-loop", "0", gif.absolutePath))
            if (!gif.exists() || gif.length() == 0L) throw ErroExplicado("Não consegui transformar esse vídeo em GIF.")
            arquivo.delete()
            return gif
        }
        return arquivo
    }
}
