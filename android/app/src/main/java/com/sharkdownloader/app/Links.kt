package com.sharkdownloader.app

import android.content.Context
import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONObject
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * Ler o link (página, API e o JavaScript do YouTube, num Python novo) é a parte lenta antes de o download
 * começar. A tela pede essa leitura assim que o link é colado ou compartilhado; o download e "Ver qualidades"
 * reaproveitam o resultado (--load-info-json) em vez de ler tudo de novo. Mesma ideia do baixador.py.
 */
object Links {
    private const val VALIDADE = 20 * 60 * 1000L // os endereços dos vídeos expiram; depois disso lê de novo

    class Leitura {
        val pronto = CountDownLatch(1)
        @Volatile var info: JSONObject? = null
        @Volatile var arquivo: File? = null // JSON do vídeo, para o download (só vídeo único)
        @Volatile var erro: Throwable? = null
        @Volatile var hora = System.currentTimeMillis()
        fun terminou() = pronto.count == 0L
        fun valida() = terminou() && erro == null && System.currentTimeMillis() - hora < VALIDADE
    }

    private val leituras = HashMap<String, Leitura>()

    private fun esquecer(url: String, l: Leitura) {
        synchronized(leituras) { if (leituras[url] === l) leituras.remove(url) }
        l.arquivo?.delete()
    }

    /** Lê o link uma vez só: quem pedir o mesmo link enquanto lê espera essa leitura em vez de começar outra. */
    fun ler(context: Context, url: String): Leitura {
        val dono: Boolean
        val l: Leitura
        val velhas: List<Pair<String, Leitura>>
        synchronized(leituras) {
            velhas = leituras.filter { it.value.terminou() && !it.value.valida() }.map { it.key to it.value }
            val atual = leituras[url]
            dono = atual == null || (atual.terminou() && !atual.valida())
            l = if (dono) Leitura().also { leituras[url] = it } else atual!!
        }
        velhas.forEach { (k, v) -> if (v !== l) esquecer(k, v) }
        if (dono) {
            try {
                Motor.esperar()
                val req = YoutubeDLRequest(url)
                req.addOption("-J")
                req.addOption("--no-playlist")
                req.addOption("--flat-playlist")
                req.addOption("--no-warnings")
                req.addOption("--cache-dir", cache(context))
                val id = "ler-${System.nanoTime()}"
                val saida = Interprete.rodar(context, req, id, null)
                    ?: YoutubeDL.getInstance().execute(req, id) { _, _, _ -> }.out
                val texto = saida.trim().lines().last { it.startsWith("{") }
                val info = JSONObject(texto)
                val unico = info.optString("_type", "video") == "video" && !info.has("entries") &&
                    (info.optJSONArray("formats")?.length() ?: 0) > 0
                if (unico) {
                    val pasta = File(context.cacheDir, "links").apply { mkdirs() }
                    l.arquivo = File(pasta, "${System.nanoTime()}.json").apply { writeText(texto) }
                }
                l.info = info
            } catch (e: Throwable) {
                l.erro = e
                esquecer(url, l)
            }
            l.hora = System.currentTimeMillis()
            l.pronto.countDown()
        }
        l.pronto.await()
        l.erro?.let { throw it }
        return l
    }

    /** Começa a ler o link em segundo plano (chamado quando o link é colado). */
    fun preparar(context: Context, url: String) {
        Thread { try { ler(context, url) } catch (_: Throwable) {} }.start()
    }

    /** A leitura já feita (ou em andamento) deste link, para o download começar sem ler de novo. */
    fun pronto(url: String): Leitura? {
        val l = synchronized(leituras) { leituras[url] } ?: return null
        if (!l.pronto.await(120, TimeUnit.SECONDS) || !l.valida()) return null
        return l.takeIf { it.arquivo?.isFile == true }
    }

    /**
     * O youtubedl-android roda o yt-dlp com --no-cache-dir: a cada link ele baixava de novo o JavaScript do
     * player do YouTube (alguns MB) e resolvia o desafio dele no QuickJS, que é lento. Com uma pasta de cache
     * isso fica guardado entre um link e outro.
     */
    fun cache(context: Context): String = File(context.cacheDir, "yt-dlp").apply { mkdirs() }.absolutePath

    /** Leituras da última vez que o app abriu já expiraram. */
    fun limpar(context: Context) {
        File(context.cacheDir, "links").deleteRecursively()
    }
}
