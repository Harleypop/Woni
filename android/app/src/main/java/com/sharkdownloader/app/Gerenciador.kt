package com.sharkdownloader.app

import android.content.Context
import android.net.Uri
import android.util.Log
import androidx.core.content.ContextCompat
import android.content.Intent
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.util.UUID
import java.util.concurrent.LinkedBlockingQueue
import java.util.concurrent.ThreadPoolExecutor
import java.util.concurrent.TimeUnit

/** Um item da lista de downloads. */
class Tarefa(val url: String, val modo: String, val ajustes: JSONObject) {
    var id: String = UUID.randomUUID().toString().take(10)
    var titulo: String = url
    var estado = "fila" // fila | baixando | processando | ok | erro | parado
    var porcentagem = 0f
    var velocidade: String? = null
    var eta: Long? = null
    var tamanhoTexto: String? = null
    var tamanho: Long? = null
    var parte = ""
    var erro: String? = null
    var detalhe: String? = null
    var arquivos = mutableListOf<String>() // nomes
    var uris = mutableListOf<String>()     // content:// de cada arquivo salvo
    var criado = System.currentTimeMillis() / 1000.0
    @Volatile var parar = false

    val ativo get() = estado == "fila" || estado == "baixando" || estado == "processando"

    @Synchronized
    fun json(completo: Boolean = false): JSONObject = JSONObject().apply {
        put("id", id); put("url", url); put("modo", modo); put("titulo", titulo); put("estado", estado)
        put("porcentagem", porcentagem.toDouble()); put("velocidade", velocidade); put("eta", eta)
        put("tamanho", tamanho); put("tamanhoTexto", tamanhoTexto); put("parte", parte)
        put("erro", erro); put("detalhe", detalhe); put("arquivos", JSONArray(arquivos)); put("criado", criado)
        if (completo) { put("ajustes", ajustes); put("uris", JSONArray(uris)) }
    }

    companion object {
        fun deJson(o: JSONObject) = Tarefa(o.getString("url"), o.optString("modo", "auto"),
            o.optJSONObject("ajustes") ?: JSONObject()).apply {
            id = o.getString("id"); titulo = o.optString("titulo", url); estado = o.optString("estado", "ok")
            porcentagem = o.optDouble("porcentagem", 0.0).toFloat()
            tamanho = if (o.isNull("tamanho")) null else o.optLong("tamanho")
            erro = o.optString("erro").takeIf { !o.isNull("erro") && it.isNotEmpty() }
            detalhe = o.optString("detalhe").takeIf { !o.isNull("detalhe") && it.isNotEmpty() }
            criado = o.optDouble("criado", criado)
            o.optJSONArray("arquivos")?.let { a -> for (i in 0 until a.length()) arquivos.add(a.getString(i)) }
            o.optJSONArray("uris")?.let { a -> for (i in 0 until a.length()) uris.add(a.getString(i)) }
            if (ativo) { estado = "parado"; erro = null } // o app foi fechado no meio
        }
    }
}

object Gerenciador {
    private lateinit var app: Context
    val tarefas = mutableListOf<Tarefa>() // mais novo primeiro
    private val executor = ThreadPoolExecutor(3, 3, 30, TimeUnit.SECONDS, LinkedBlockingQueue())

    private val historico get() = File(app.filesDir, "historico.json")

    fun iniciar(context: Context) {
        app = context.applicationContext
        try {
            val a = JSONArray(historico.readText())
            synchronized(tarefas) { for (i in 0 until a.length()) tarefas.add(Tarefa.deJson(a.getJSONObject(i))) }
        } catch (_: Exception) {
        }
    }

    fun salvar() {
        val a = JSONArray()
        synchronized(tarefas) { tarefas.take(500).forEach { a.put(it.json(completo = true)) } }
        try {
            val temp = File(app.filesDir, "historico.json.tmp")
            temp.writeText(a.toString())
            temp.renameTo(historico)
        } catch (e: Exception) {
            Log.w("Gerenciador", "não salvou o histórico", e)
        }
    }

    fun lista(): String = JSONArray().apply { synchronized(tarefas) { tarefas.forEach { put(it.json()) } } }.toString()

    fun achar(id: String) = synchronized(tarefas) { tarefas.firstOrNull { it.id == id } }

    fun ativos() = synchronized(tarefas) { tarefas.filter { it.ativo } }

    fun baixar(url: String, modo: String, ajustes: JSONObject): Tarefa {
        val limite = ajustes.optInt("simultaneos", 3).coerceIn(1, 5)
        if (limite > executor.maximumPoolSize) { executor.maximumPoolSize = limite; executor.corePoolSize = limite }
        else { executor.corePoolSize = limite; executor.maximumPoolSize = limite }
        val t = Tarefa(url, modo, ajustes)
        synchronized(tarefas) { tarefas.add(0, t) }
        enfileirar(t)
        return t
    }

    private fun enfileirar(t: Tarefa) {
        ContextCompat.startForegroundService(app, Intent(app, ServicoDownload::class.java))
        executor.execute {
            try {
                Baixador(app, t).rodar()
            } finally {
                salvar()
            }
        }
    }

    fun parar(ids: List<String>) {
        val alvo = if (ids.isEmpty()) ativos() else ids.mapNotNull { achar(it) }
        alvo.filter { it.estado == "fila" || it.estado == "baixando" }.forEach {
            it.parar = true
            try { YoutubeDL.getInstance().destroyProcessById(it.id) } catch (_: Exception) {}
            if (it.estado == "fila") it.estado = "parado"
        }
    }

    fun repetir(ids: List<String>) {
        ids.mapNotNull { achar(it) }.filter { it.estado == "erro" || it.estado == "parado" }.forEach {
            synchronized(it) {
                it.estado = "fila"; it.erro = null; it.detalhe = null; it.parar = false
                it.porcentagem = 0f; it.velocidade = null; it.eta = null; it.parte = ""
                it.arquivos.clear(); it.uris.clear()
            }
            enfileirar(it)
        }
    }

    fun remover(ids: List<String>?) {
        synchronized(tarefas) {
            tarefas.removeAll { !it.ativo && (ids == null || it.id in ids) }
        }
        salvar()
    }

    fun uri(id: String): Uri? = achar(id)?.uris?.firstOrNull()?.let { Uri.parse(it) }
}

/** Baixa uma tarefa: monta as opções do yt-dlp, roda, trata mudo/GIF e publica em Download/Shark Downloader. */
class Baixador(private val context: Context, private val t: Tarefa) {

    private val alturas = mapOf("8k" to 4320, "4k" to 2160, "1440" to 1440, "1080" to 1080, "720" to 720,
        "480" to 480, "360" to 360, "240" to 240, "144" to 144)
    private val codecs = mapOf("h264" to "vcodec:h264", "av1" to "vcodec:av01", "vp9" to "vcodec:vp9")

    private val rxProgresso = Regex("""\[download]\s+[\d.]+%\s+of\s+~?\s*([\d.]+\s*\w+)(?:\s+at\s+([\d.]+\s*\w+/s))?""")
    private val rxDestino = Regex("""\[download] Destination: (.+)$""")
    private val rxItem = Regex("""\[download] Downloading (?:item|video) (\d+) of (\d+)""")

    fun rodar() {
        if (t.parar) { t.estado = "parado"; return }
        val pasta = File(context.getExternalFilesDir(null) ?: context.filesDir, "baixando/${t.id}")
        try {
            Motor.esperar()
            pasta.mkdirs()
            val resultado = File(pasta, ".resultado.txt")
            val req = montar(pasta, resultado)
            var item = ""
            YoutubeDL.getInstance().execute(req, t.id) { progresso: Float, eta: Long, linha: String ->
                synchronized(t) {
                    rxItem.find(linha)?.let { item = "${it.groupValues[1]} de ${it.groupValues[2]}" }
                    rxDestino.find(linha)?.let { m ->
                        val nome = File(m.groupValues[1].trim()).name
                        t.titulo = nome.substringBeforeLast('.').replace(Regex("""\s*\[[^\]]+]$"""), "")
                    }
                    rxProgresso.find(linha)?.let { m ->
                        t.tamanhoTexto = m.groupValues[1].replace(" ", "")
                        t.velocidade = m.groupValues[2].ifEmpty { null }
                    }
                    if (progresso >= 0) {
                        t.estado = "baixando"; t.porcentagem = progresso; t.eta = if (eta >= 0) eta else null
                    }
                    if (linha.startsWith("[Merger]") || linha.startsWith("[ExtractAudio]") ||
                        linha.startsWith("[VideoRemuxer]") || linha.startsWith("[FixupM3u8]")) {
                        t.estado = "processando"; t.velocidade = null; t.eta = null
                    }
                    t.parte = item
                }
            }
            synchronized(t) { t.estado = "processando"; t.velocidade = null; t.eta = null }
            val finais = if (resultado.exists()) resultado.readLines().filter { it.isNotBlank() } else emptyList()
            for (linha in finais.distinct()) {
                val campos = linha.split('\t')
                var arquivo = File(campos[0])
                if (!arquivo.exists()) continue
                arquivo = posProcessar(arquivo, campos)
                val uri = Publicador.salvar(context, arquivo)
                synchronized(t) {
                    t.arquivos.add(arquivo.name); t.uris.add(uri.toString())
                    t.tamanho = (t.tamanho ?: 0L) + arquivo.length()
                }
                arquivo.delete()
            }
            synchronized(t) {
                if (t.arquivos.isEmpty()) { t.estado = "erro"; t.erro = "Nenhum arquivo foi salvo." }
                else { t.estado = "ok"; t.porcentagem = 100f }
            }
        } catch (e: Throwable) {
            synchronized(t) {
                if (t.parar) { t.estado = "parado"; t.velocidade = null; t.eta = null }
                else {
                    val msg = Erros.limpar(e.message ?: e.javaClass.simpleName)
                    val texto = Erros.explicar(msg)
                    t.estado = "erro"; t.erro = texto; t.detalhe = if (texto != msg) msg else null
                    t.velocidade = null; t.eta = null
                    Log.w("Baixador", "falhou: $msg", e)
                }
            }
        } finally {
            pasta.deleteRecursively()
        }
    }

    private fun montar(pasta: File, resultado: File): YoutubeDLRequest {
        val aj = t.ajustes
        val modelo = if (t.modo == "mudo") "%(title).150B (mudo) [%(id)s].%(ext)s" else "%(title).150B [%(id)s].%(ext)s"
        val req = YoutubeDLRequest(t.url)
        req.addOption("-o", File(pasta, modelo).absolutePath)
        req.addOption("--windows-filenames")
        req.addOption("--no-mtime")
        req.addOption("--newline")
        req.addOption(if (aj.optBoolean("playlist", false)) "--yes-playlist" else "--no-playlist")
        req.addCommands(listOf("--print-to-file",
            "after_move:%(filepath)s\t%(extractor_key)s\t%(duration)s\t%(acodec)s", resultado.absolutePath))

        val formato = aj.optString("formato", "auto")
        var codec = aj.optString("codec", "h264")
        if (formato == "webm" && codec == "h264") codec = "vp9" // webm não aceita h264

        if (t.modo == "auto" || t.modo == "mudo") {
            val ordem = mutableListOf<String>()
            alturas[aj.optString("qualidade", "1080")]?.let { ordem.add("res:$it") }
            ordem.add(codecs[codec] ?: "vcodec:h264")
            if (codec == "h264") ordem.add("acodec:aac")
            req.addOption("-S", ordem.joinToString(","))
        }
        when (t.modo) {
            "auto" -> {
                req.addOption("-f", "bv*+ba/b")
                if (formato == "auto") req.addOption("--merge-output-format", "mp4/mkv")
                else { req.addOption("--merge-output-format", formato); req.addOption("--remux-video", formato) }
            }
            "audio" -> {
                req.addOption("-f", "ba/b")
                req.addOption("-x")
                val af = aj.optString("audioFormato", "mp3")
                req.addOption("--audio-format", when (af) { "melhor" -> "best"; "ogg" -> "vorbis"; else -> af })
                req.addOption("--audio-quality", aj.optString("bitrate", "320").trimEnd('k') + "K")
            }
            "mudo" -> req.addOption("-f", "bv*/b")
        }
        return req
    }

    private fun posProcessar(arquivo: File, campos: List<String>): File {
        val extrator = campos.getOrNull(1) ?: ""
        if (t.modo == "mudo") {
            val formato = t.ajustes.optString("formato", "auto")
            val ext = if (formato in listOf("mp4", "webm", "mkv")) formato else arquivo.extension
            val destino = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".sem-audio.$ext")
            Ffmpeg.rodar(context, listOf("-y", "-v", "error", "-i", arquivo.absolutePath, "-map", "0:v",
                "-c", "copy", "-an", destino.absolutePath))
            val final = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".$ext")
            arquivo.delete()
            destino.renameTo(final)
            return final
        }
        if (t.modo == "auto" && extrator == "Twitter" && t.ajustes.optBoolean("gif", true)) {
            val duracao = campos.getOrNull(2)?.toDoubleOrNull() ?: 0.0
            val semAudio = campos.getOrNull(3).let { it == null || it == "none" || it == "NA" }
            if (semAudio && duracao > 0 && duracao < 60) {
                val gif = File(arquivo.parentFile, arquivo.nameWithoutExtension + ".gif")
                Ffmpeg.rodar(context, listOf("-y", "-v", "error", "-i", arquivo.absolutePath, "-vf",
                    "fps=15,scale='min(480,iw)':-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse",
                    "-loop", "0", gif.absolutePath))
                arquivo.delete()
                return gif
            }
        }
        return arquivo
    }
}
