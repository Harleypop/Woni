package com.sharkdownloader.app

import android.content.Context
import android.net.Uri
import android.provider.OpenableColumns
import org.json.JSONObject
import java.io.File
import java.util.Locale

/**
 * Aba "Cortar": o vídeo escolhido no seletor do Android é copiado para o cache, o ffmpeg salva o trecho
 * e o resultado vai para Download/Woni. O andamento é avisado pela função [avisar] (vira window.corteAndamento).
 */
object Cortador {
    @Volatile var escolhido: Uri? = null
    @Volatile private var processo: Process? = null
    @Volatile private var parar = false
    @Volatile var rodando = false
        private set
    @Volatile var ultimoSalvo: Uri? = null
        private set

    private val SO_AUDIO = setOf("mp3", "m4a", "aac", "opus", "ogg", "wav", "flac")

    fun nome(context: Context, uri: Uri): String {
        try {
            context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
                if (c.moveToFirst()) c.getString(0)?.let { return it }
            }
        } catch (_: Exception) {
        }
        return uri.lastPathSegment?.substringAfterLast('/') ?: "video.mp4"
    }

    private fun rotulo(s: Double): String {
        val t = Math.round(s).toInt()
        val h = t / 3600; val m = t % 3600 / 60; val ss = t % 60
        return if (h > 0) String.format(Locale.US, "%dh%02dm%02ds", h, m, ss) else String.format(Locale.US, "%dm%02ds", m, ss)
    }

    fun parar() {
        parar = true
        processo?.destroy()
    }

    /** Roda numa thread própria. temVideo/temAudio vêm da interface (o <video> já leu o arquivo). */
    fun cortar(context: Context, inicio: Double, fim: Double, preciso: Boolean, som: Boolean,
               temVideo: Boolean, avisar: (JSONObject) -> Unit) {
        val uri = escolhido ?: return avisar(JSONObject().put("estado", "erro").put("erro", "Escolha o vídeo de novo."))
        if (rodando) return
        rodando = true; parar = false
        val pasta = File(context.cacheDir, "corte").apply { deleteRecursively(); mkdirs() }
        try {
            if (fim - inicio < 0.1) throw IllegalStateException("O trecho precisa ter pelo menos um décimo de segundo.")
            avisar(JSONObject().put("estado", "copiando").put("porcentagem", 0))
            val original = nome(context, uri)
            var ext = original.substringAfterLast('.', "mp4").lowercase().take(5)
            val entrada = File(pasta, "entrada.$ext")
            context.contentResolver.openInputStream(uri)?.use { i -> entrada.outputStream().use { i.copyTo(it) } }
                ?: throw IllegalStateException("Não deu para ler o vídeo escolhido.")
            Motor.esperar()
            val soAudio = !temVideo || ext in SO_AUDIO
            val duracao = fim - inicio
            val args = mutableListOf("-hide_banner", "-nostdin", "-y", "-loglevel", "error", "-progress", "pipe:1", "-nostats",
                "-ss", String.format(Locale.US, "%.3f", inicio), "-i", entrada.absolutePath,
                "-t", String.format(Locale.US, "%.3f", duracao))
            when {
                soAudio -> args += listOf("-map", "0:a", "-c", "copy")
                preciso -> {
                    ext = "mp4"
                    args += listOf("-map", "0:v:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                        "-pix_fmt", "yuv420p", "-movflags", "+faststart")
                    args += if (som) listOf("-map", "0:a:0?", "-c:a", "aac", "-b:a", "192k") else listOf("-an")
                }
                else -> {
                    args += listOf("-map", "0:v:0", "-c", "copy", "-avoid_negative_ts", "make_zero")
                    args += if (som) listOf("-map", "0:a?") else listOf("-an")
                    if (ext in setOf("mp4", "m4v", "mov")) args += listOf("-movflags", "+faststart")
                }
            }
            val base = original.substringBeforeLast('.').ifBlank { "video" }.take(120)
            val saida = File(pasta, "$base (corte ${rotulo(inicio)}-${rotulo(fim)}${if (!som && !soAudio) ", mudo" else ""}).$ext")
            args += listOf("-sn", "-dn", saida.absolutePath)
            val p = Ffmpeg.iniciar(context, args)
            processo = p
            val erros = StringBuilder()
            Thread { p.errorStream.bufferedReader().forEachLine { erros.appendLine(it) } }.start()
            p.inputStream.bufferedReader().forEachLine { linha ->
                val (chave, valor) = linha.trim().split("=", limit = 2).let { it[0] to it.getOrElse(1) { "" } }
                if ((chave == "out_time_us" || chave == "out_time_ms") && valor.all { it.isDigit() } && valor.isNotEmpty()) {
                    val pct = (valor.toLong() / 1e6 / duracao * 100).coerceIn(0.0, 99.0)
                    avisar(JSONObject().put("estado", "rodando").put("porcentagem", pct))
                }
            }
            val codigo = p.waitFor()
            if (parar) return avisar(JSONObject().put("estado", "parado"))
            if (codigo != 0 || !saida.exists() || saida.length() == 0L) {
                val ultima = erros.toString().trim().lines().lastOrNull().orEmpty().take(300)
                throw IllegalStateException("O ffmpeg não conseguiu cortar: " + ultima.ifBlank { "código $codigo" })
            }
            ultimoSalvo = Publicador.salvar(context, saida)
            avisar(JSONObject().put("estado", "ok").put("porcentagem", 100).put("arquivo", saida.name)
                .put("pasta", "Download/${Publicador.SUBPASTA}"))
        } catch (e: Throwable) {
            if (parar) avisar(JSONObject().put("estado", "parado"))
            else avisar(JSONObject().put("estado", "erro").put("erro", e.message ?: e.javaClass.simpleName))
        } finally {
            processo = null
            rodando = false
            pasta.deleteRecursively()
        }
    }
}
