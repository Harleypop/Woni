package com.sharkdownloader.app

import android.app.Application
import android.content.Context
import android.util.Log
import com.yausername.ffmpeg.FFmpeg
import com.yausername.youtubedl_android.YoutubeDL
import java.util.concurrent.Executors

class App : Application() {
    override fun onCreate() {
        super.onCreate()
        Links.limpar(this)
        Gerenciador.iniciar(this)
        Motor.iniciar(this)
    }
}

/** Prepara o yt-dlp e o ffmpeg (na primeira vez descompacta o Python, leva alguns segundos). */
object Motor {
    @Volatile var pronto = false
    @Volatile var erro: String? = null
    @Volatile var versao: String? = null
    @Volatile var atualizando = false
    @Volatile var mensagemAtualizacao: String? = null

    private val fila = Executors.newSingleThreadExecutor()
    private val esperando = Object()
    private const val UM_DIA = 24 * 60 * 60 * 1000L

    fun iniciar(app: Application) {
        fila.execute {
            try {
                YoutubeDL.getInstance().init(app)
                FFmpeg.getInstance().init(app)
                versao = YoutubeDL.getInstance().version(app)
                pronto = true
                Interprete.iniciar(app) // o Python já abre e carrega o yt-dlp antes do primeiro link
            } catch (e: Throwable) {
                Log.e("Motor", "falha ao iniciar", e)
                erro = "Não deu para preparar o yt-dlp: ${e.message}"
            }
            synchronized(esperando) { esperando.notifyAll() }
            // Os sites mudam com frequência: confere uma atualização do yt-dlp por dia, sem perguntar.
            val prefs = app.getSharedPreferences("motor", Context.MODE_PRIVATE)
            if (pronto && System.currentTimeMillis() - prefs.getLong("ultimaAtualizacao", 0) > UM_DIA) {
                atualizar(app, silencioso = true)
            }
        }
    }

    /** Bloqueia a thread de download até o motor estar pronto. */
    fun esperar() {
        synchronized(esperando) {
            while (!pronto && erro == null) esperando.wait(500)
        }
        erro?.let { throw IllegalStateException(it) }
    }

    fun atualizar(context: Context, silencioso: Boolean = false) {
        if (atualizando) return
        atualizando = true
        if (!silencioso) mensagemAtualizacao = "Atualizando o yt-dlp…"
        val trabalho = Runnable {
            try {
                val status = YoutubeDL.getInstance().updateYoutubeDL(context, YoutubeDL.UpdateChannel.STABLE)
                versao = YoutubeDL.getInstance().version(context)
                context.getSharedPreferences("motor", Context.MODE_PRIVATE).edit()
                    .putLong("ultimaAtualizacao", System.currentTimeMillis()).apply()
                if (status == YoutubeDL.UpdateStatus.DONE) Interprete.atualizado()
                mensagemAtualizacao = if (status == YoutubeDL.UpdateStatus.DONE)
                    "yt-dlp atualizado para $versao." else "Você já está na versão mais recente ($versao)."
            } catch (e: Throwable) {
                Log.w("Motor", "falha ao atualizar", e)
                mensagemAtualizacao = if (silencioso) null else "Não deu para atualizar: ${e.message}"
            } finally {
                atualizando = false
            }
        }
        if (silencioso) trabalho.run() else Thread(trabalho).start()
    }
}
