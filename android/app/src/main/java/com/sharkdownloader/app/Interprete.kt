package com.sharkdownloader.app

import android.content.Context
import android.util.Log
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONArray
import org.json.JSONObject
import java.io.BufferedWriter
import java.io.File
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch

/** O yt-dlp terminou com erro (o texto é o que ele escreveu nos erros, como no youtubedl-android). */
class ErroYtdlp(msg: String) : Exception(msg)

/**
 * Um Python que fica aberto com o yt-dlp já carregado (assets/motor.py).
 *
 * O youtubedl-android abre um Python novo a cada comando, e só abrir o Python e carregar o yt-dlp leva alguns
 * segundos no celular: ler o link e depois baixar pagava isso duas vezes. Aqui o Python abre junto com o app e
 * recebe os comandos já pronto. Usa os mesmos arquivos que o youtubedl-android descompactou (Python, yt-dlp,
 * ffmpeg, QuickJS). Se o motor não abrir ou cair, [rodar] devolve null e quem chamou usa o youtubedl-android.
 */
object Interprete {
    private class Pedido(val callback: ((Float, Long, String) -> Unit)?) {
        val saida = StringBuilder()
        val erros = StringBuilder()
        val fim = CountDownLatch(1)
        @Volatile var codigo = -1
        @Volatile var morreu = false
        var progresso = -1f
        var eta = -1L
    }

    private val rxProgresso = Regex("""\[download]\s+(\d+\.\d)% .* ETA (\d+):(\d+)""")
    private val pedidos = ConcurrentHashMap<String, Pedido>()
    private var processo: Process? = null
    private var escritor: BufferedWriter? = null
    private var quedas = 0
    private var carregado = CountDownLatch(1) // o motor avisou que o yt-dlp está carregado
    @Volatile private var reiniciar = false

    private fun arquivos(context: Context): Triple<File, File, File> {
        val base = File(context.noBackupFilesDir, "youtubedl-android")
        val nativo = File(context.applicationInfo.nativeLibraryDir)
        return Triple(File(nativo, "libpython.so"), File(File(base, "yt-dlp"), "yt-dlp"), nativo)
    }

    /** Abre o motor (se ainda não estiver aberto). Chamado quando o app abre, para o primeiro link já achar tudo pronto. */
    @Synchronized
    fun iniciar(context: Context): Boolean {
        processo?.let { if (it.isAlive) return true }
        if (quedas >= 3) return false // caiu demais: fica no youtubedl-android
        if (!Motor.pronto) return false
        return try {
            val (python, ytdlp, nativo) = arquivos(context)
            if (!python.exists() || !ytdlp.exists()) return false
            val script = File(context.filesDir, "motor.py")
            context.assets.open("motor.py").use { e -> script.outputStream().use { e.copyTo(it) } }
            val pacotes = File(File(context.noBackupFilesDir, "youtubedl-android"), "packages")
            val pb = ProcessBuilder(python.absolutePath, "-u", script.absolutePath, ytdlp.absolutePath)
            pb.environment().apply {
                // Igual ao youtubedl-android (executeImpl).
                this["LD_LIBRARY_PATH"] = listOf("python", "ffmpeg", "aria2c")
                    .joinToString(":") { File(pacotes, "$it/usr/lib").absolutePath }
                this["SSL_CERT_FILE"] = File(pacotes, "python/usr/etc/tls/cert.pem").absolutePath
                this["PATH"] = System.getenv("PATH") + ":" + nativo.absolutePath
                this["PYTHONHOME"] = File(pacotes, "python/usr").absolutePath
                this["HOME"] = File(pacotes, "python/usr").absolutePath
                this["TMPDIR"] = context.cacheDir.absolutePath
                this["PYTHONIOENCODING"] = "utf-8"
            }
            val p = pb.start()
            carregado = CountDownLatch(1)
            processo = p
            escritor = p.outputStream.bufferedWriter(Charsets.UTF_8)
            Thread({ ler(p) }, "motor-saida").start()
            Thread({
                p.errorStream.bufferedReader().forEachLine { Log.w("Interprete", it) }
            }, "motor-erros").start()
            true
        } catch (e: Throwable) {
            Log.w("Interprete", "não abriu", e)
            quedas++
            processo = null
            false
        }
    }

    private fun ler(p: Process) {
        try {
            p.inputStream.bufferedReader(Charsets.UTF_8).forEachLine { linha ->
                val o = try { JSONObject(linha) } catch (_: Exception) { return@forEachLine }
                if (o.has("pronto")) {
                    Log.i("Interprete", "pronto: yt-dlp ${o.optString("pronto")}")
                    carregado.countDown()
                    return@forEachLine
                }
                val pedido = pedidos[o.optString("id")] ?: return@forEachLine
                if (o.has("fim")) {
                    pedido.codigo = o.optInt("fim", 1)
                    o.optString("erro").takeIf { it.isNotEmpty() && it != "parado" }?.let { pedido.erros.append(it).append('\n') }
                    pedido.fim.countDown()
                    return@forEachLine
                }
                val texto = o.optString("l")
                if (o.optString("c") == "e") { pedido.erros.append(texto).append('\n'); return@forEachLine }
                pedido.saida.append(texto).append('\n')
                rxProgresso.find(texto)?.let { m ->
                    pedido.progresso = m.groupValues[1].toFloat()
                    pedido.eta = m.groupValues[2].toLong() * 60 + m.groupValues[3].toLong()
                }
                try { pedido.callback?.invoke(pedido.progresso, pedido.eta, texto) } catch (e: Throwable) { Log.w("Interprete", "callback", e) }
            }
        } catch (_: Throwable) {
        }
        // O Python fechou: quem estava esperando volta para o youtubedl-android.
        synchronized(this) {
            // Só conta como queda se caiu no meio de um comando (o Android pode fechar o Python com o app parado).
            if (processo === p) { processo = null; if (!reiniciar && pedidos.values.any { it.fim.count > 0 }) quedas++ }
            reiniciar = false
        }
        for ((_, pedido) in pedidos) if (pedido.fim.count > 0) { pedido.morreu = true; pedido.fim.countDown() }
    }

    /**
     * Roda o yt-dlp com as opções do pedido. Devolve a saída (como YoutubeDLResponse.out), lança [ErroYtdlp]
     * se o yt-dlp terminou com erro, ou devolve null se o motor não está disponível (use o youtubedl-android).
     */
    fun rodar(context: Context, req: YoutubeDLRequest, id: String, callback: ((Float, Long, String) -> Unit)?): String? {
        if (!iniciar(context)) return null
        if (!carregado.await(30, java.util.concurrent.TimeUnit.SECONDS)) {
            // Abriu mas não carregou o yt-dlp: desiste do motor e fica no youtubedl-android.
            Log.w("Interprete", "o motor não carregou em 30 s")
            quedas = 3
            fechar()
            return null
        }
        val (_, _, nativo) = arquivos(context)
        File(nativo, "libqjs.so").takeIf { it.exists() }?.let { req.addOption("--js-runtimes", "quickjs:${it.absolutePath}") }
        req.addOption("--ffmpeg-location", File(nativo, "libffmpeg.so").absolutePath)
        val pedido = Pedido(callback)
        pedidos[id] = pedido
        try {
            val comando = JSONObject().put("id", id).put("args", JSONArray(req.buildCommand()))
            synchronized(this) {
                val e = escritor ?: return null
                e.write(comando.toString()); e.write("\n"); e.flush()
            }
            pedido.fim.await()
            if (pedido.morreu) return null
            if (pedido.codigo != 0) throw ErroYtdlp(pedido.erros.toString().ifBlank { "o yt-dlp terminou com erro ${pedido.codigo}" })
            return pedido.saida.toString()
        } catch (e: java.io.IOException) {
            Log.w("Interprete", "não deu para mandar o comando", e)
            return null
        } finally {
            pedidos.remove(id)
            if (reiniciar && pedidos.isEmpty()) fechar()
        }
    }

    /** Para o download desse comando (no próximo pedaço que chegar). */
    fun parar(id: String) {
        if (!pedidos.containsKey(id)) return
        try {
            synchronized(this) { escritor?.apply { write(JSONObject().put("parar", id).toString()); write("\n"); flush() } }
        } catch (_: Exception) {
        }
    }

    /** O yt-dlp foi atualizado: o motor reabre com a versão nova assim que não tiver nada rodando. */
    fun atualizado() {
        reiniciar = true
        if (pedidos.isEmpty()) fechar()
    }

    @Synchronized
    private fun fechar() {
        val p = processo ?: run { reiniciar = false; return }
        try { escritor?.close() } catch (_: Exception) {}
        p.destroy()
        processo = null
        escritor = null
    }
}
