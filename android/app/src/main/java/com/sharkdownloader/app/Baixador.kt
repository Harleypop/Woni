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
 * Baixa uma tarefa: monta as opções do yt-dlp, roda, trata o modo mudo e publica em Download/Woni.
 * Mesmas regras do programa do computador (baixador.py, montar_opcoes).
 */
class Baixador(private val context: Context, private val t: Tarefa) {

    private val alturas = mapOf("8k" to 4320, "4k" to 2160, "1440" to 1440, "1080" to 1080, "720" to 720,
        "480" to 480, "360" to 360, "240" to 240, "144" to 144)
    private val codecs = mapOf("h264" to "vcodec:h264", "av1" to "vcodec:av01", "vp9" to "vcodec:vp9")
    // GIF saiu do app: um GIF antigo do histórico tenta de novo como vídeo normal.
    private val modo = if (t.modo in listOf("auto", "audio", "mudo")) t.modo else "auto"

    private val rxProgresso = Regex("""\[download]\s+[\d.]+%\s+of\s+~?\s*([\d.]+\s*\w+)(?:\s+at\s+([\d.]+\s*\w+/s))?""")
    private val rxDestino = Regex("""\[download] Destination: (.+)$""")
    private val rxItem = Regex("""\[download] Downloading (?:item|video) (\d+) of (\d+)""")
    private val processos = listOf("[Merger]", "[ExtractAudio]", "[VideoRemuxer]", "[FixupM3u8]",
        "[EmbedThumbnail]", "[Metadata]", "[ThumbnailsConvertor]")

    fun rodar() {
        if (t.parar) { t.estado = "parado"; return }
        val pasta = File(context.getExternalFilesDir(null) ?: context.filesDir, "baixando/${t.id}")
        try {
            Motor.esperar()
            pasta.deleteRecursively()
            pasta.mkdirs()
            val resultado = File(pasta, ".resultado.txt")
            val infoArq = File(pasta, ".info.txt")
            val sufixo = if (modo == "mudo") " (mudo)" else ""
            // Link já lido quando foi colado: baixa direto do JSON, sem ler a página de novo.
            val pronto = if (t.ajustes.optBoolean("playlist", false)) null else Links.pronto(t.url)
            if (t.parar) { t.estado = "parado"; return }
            pronto?.info?.let { info ->
                synchronized(t) {
                    info.optString("title").takeIf { it.isNotEmpty() && !info.isNull("title") }?.let { t.titulo = it }
                    if (t.miniatura == null) t.miniatura = Formatos.miniatura(info)
                }
            }
            val modelo = File(pasta, "%(title).150B$sufixo [%(id)s].%(ext)s")
            executar(montar(t.url, modelo, resultado, infoArq, pronto?.arquivo), infoArq)

            synchronized(t) { t.estado = "processando"; t.velocidade = null; t.eta = null }
            val finais = if (resultado.exists()) resultado.readLines().filter { it.isNotBlank() }.distinct() else emptyList()
            for (linha in finais) {
                val campos = linha.split('\t')
                val arquivo = File(campos[0])
                if (arquivo.exists()) publicar(posProcessar(arquivo, campos))
            }
            synchronized(t) {
                if (t.arquivos.isEmpty()) { t.estado = "erro"; t.erro = "Nenhum arquivo foi salvo." }
                else { t.estado = "ok"; t.porcentagem = 100f; t.parte = "" }
            }
        } catch (e: Throwable) {
            synchronized(t) {
                t.velocidade = null; t.eta = null
                when {
                    t.parar -> t.estado = "parado"
                    e is ErroExplicado -> { t.estado = "erro"; t.erro = e.message; t.detalhe = null }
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

    private fun executar(req: YoutubeDLRequest, infoArq: File) {
        var item = ""
        val aoLer = { progresso: Float, eta: Long, linha: String ->
            synchronized(t) {
                rxItem.find(linha)?.let { item = "${it.groupValues[1]} de ${it.groupValues[2]}" }
                rxDestino.find(linha)?.let { m ->
                    lerInfo(infoArq)
                    if (t.titulo == t.url) {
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
                    t.estado = "baixando" // alguns sites baixam sem mostrar porcentagem
                }
                if (processos.any { linha.startsWith(it) }) {
                    t.estado = "processando"; t.velocidade = null; t.eta = null
                }
                t.parte = item
            }
        }
        // Primeiro o motor que já está aberto; se não estiver disponível, o youtubedl-android (abre um Python novo).
        if (Interprete.rodar(context, req, t.id, aoLer) == null) {
            if (t.parar) throw ErroExplicado("parado")
            YoutubeDL.getInstance().execute(req, t.id) { p, e, l -> aoLer(p, e, l) }
        }
    }

    /** Título e miniatura do vídeo atual (o yt-dlp escreve uma linha JSON por vídeo antes de baixar). */
    private fun lerInfo(infoArq: File) {
        try {
            val linha = infoArq.takeIf { it.exists() }?.readLines()?.lastOrNull { it.startsWith("{") } ?: return
            val info = JSONObject(linha)
            info.optString("title").takeIf { it.isNotEmpty() && !info.isNull("title") }?.let { t.titulo = it }
            if (t.miniatura == null) t.miniatura = Formatos.miniatura(info)
        } catch (_: Exception) {
        }
    }

    // ---------------------------------------------------------------- opções do yt-dlp

    private fun montar(url: String, modelo: File, resultado: File, infoArq: File, json: File?): YoutubeDLRequest {
        val aj = t.ajustes
        val req = YoutubeDLRequest(url)
        // Se os endereços tiverem expirado, o próprio yt-dlp lê o link de novo (webpage_url) e baixa.
        if (json != null) req.addOption("--load-info-json", json.absolutePath)
        // Vídeos em pedaços (HLS/DASH: Twitter, Instagram, lives...) baixam 4 pedaços de uma vez.
        req.addOption("-N", "4")
        req.addOption("--cache-dir", Links.cache(context))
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

        val formato = aj.optString("formato", "auto")
        var codec = aj.optString("codec", "h264")
        if (formato == "webm" && codec == "h264") codec = "vp9" // webm não aceita h264

        if (modo == "auto" || modo == "mudo") {
            val ordem = mutableListOf<String>()
            alturas[aj.optString("qualidade", "1080")]?.let { ordem.add("res:$it") }
            ordem.add(codecs[codec] ?: "vcodec:h264")
            if (codec == "h264") ordem.add("acodec:aac")
            req.addOption("-S", ordem.joinToString(","))
        }
        var f = when (modo) {
            "audio" -> "ba/b"
            "mudo" -> "bv*/b"
            else -> "bv*+ba/b"
        }
        val escolhido = aj.optString("formatoEscolhido") // qualidade escolhida na lista do link
        if (escolhido.isNotEmpty() && !aj.isNull("formatoEscolhido"))
            f = if (modo == "audio") escolhido else "$escolhido/$f"
        req.addOption("-f", f)
        when (modo) {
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

        return req
    }

    // ---------------------------------------------------------------- depois do download

    private fun posProcessar(arquivo: File, campos: List<String>): File {
        if (modo == "mudo") {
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
        return arquivo
    }
}
