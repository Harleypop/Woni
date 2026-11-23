package com.sharkdownloader.app

import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.PowerManager
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.app.ServiceCompat

/** Mantém os downloads rodando com a tela apagada ou o app em segundo plano, com uma notificação de progresso. */
class ServicoDownload : Service() {
    private val handler = Handler(Looper.getMainLooper())
    private var trava: PowerManager.WakeLock? = null
    private val vistos = mutableSetOf<String>() // downloads acompanhados nesta rodada

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        criarCanais(this)
        trava = (getSystemService(Context.POWER_SERVICE) as PowerManager)
            .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "shark:download").apply { acquire(6 * 60 * 60 * 1000L) }
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        val tipo = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) ServiceInfo.FOREGROUND_SERVICE_TYPE_DATA_SYNC else 0
        ServiceCompat.startForeground(this, ID_PROGRESSO, notificacao(), tipo)
        handler.removeCallbacksAndMessages(null)
        handler.post(atualizar)
        return START_NOT_STICKY
    }

    private val atualizar = object : Runnable {
        override fun run() {
            val ativos = Gerenciador.ativos()
            ativos.forEach { vistos.add(it.id) }
            if (ativos.isEmpty()) {
                avisarConcluidos()
                ServiceCompat.stopForeground(this@ServicoDownload, ServiceCompat.STOP_FOREGROUND_REMOVE)
                stopSelf()
                return
            }
            NotificationManagerCompat.from(this@ServicoDownload).apply {
                if (areNotificationsEnabled()) try { notify(ID_PROGRESSO, notificacao()) } catch (_: SecurityException) {}
            }
            handler.postDelayed(this, 1000)
        }
    }

    private fun abrirApp() = PendingIntent.getActivity(this, 0,
        Intent(this, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
        PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT)

    private fun notificacao(): android.app.Notification {
        val ativos = Gerenciador.ativos()
        val baixando = ativos.filter { it.estado == "baixando" }
        val titulo = when {
            ativos.size == 1 -> ativos[0].titulo
            ativos.isEmpty() -> "Preparando…"
            else -> "${ativos.size} downloads"
        }
        val media = if (baixando.isEmpty()) 0 else baixando.map { it.porcentagem }.average().toInt()
        val texto = when {
            baixando.isNotEmpty() -> "$media%" + (baixando.firstOrNull()?.velocidade?.let { " · $it" } ?: "")
            ativos.any { it.estado == "processando" } -> "Processando…"
            else -> "Na fila"
        }
        return NotificationCompat.Builder(this, CANAL_PROGRESSO)
            .setSmallIcon(R.drawable.ic_notificacao)
            .setContentTitle(titulo)
            .setContentText(texto)
            .setProgress(100, media, baixando.isEmpty())
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setSilent(true)
            .setContentIntent(abrirApp())
            .build()
    }

    private fun avisarConcluidos() {
        val daRodada = synchronized(Gerenciador.tarefas) { Gerenciador.tarefas.filter { it.id in vistos } }
        vistos.clear()
        if (!getSharedPreferences("prefs", Context.MODE_PRIVATE).getBoolean("notificar", true)) return
        val recentes = daRodada.filter { it.estado == "ok" }
        val erros = daRodada.count { it.estado == "erro" }
        if (recentes.isEmpty() && erros == 0) return
        val texto = when {
            recentes.size == 1 && erros == 0 -> recentes[0].titulo.takeIf { it != recentes[0].url }
                ?: recentes[0].arquivos.firstOrNull() ?: recentes[0].url
            recentes.isEmpty() && erros == 1 -> daRodada.first { it.estado == "erro" }.let { "${it.titulo}: ${it.erro ?: ""}" }
            erros == 0 -> "${recentes.size} arquivos em Download/${Publicador.SUBPASTA}"
            else -> "Alguns downloads deram erro. Toque para ver."
        }
        val n = NotificationCompat.Builder(this, CANAL_CONCLUIDO)
            .setSmallIcon(R.drawable.ic_notificacao)
            .setContentTitle(when {
                erros == 0 -> "Download concluído"
                recentes.isEmpty() -> "Erro no download"
                else -> "Downloads terminaram"
            })
            .setStyle(NotificationCompat.BigTextStyle().bigText(texto))
            .setContentText(texto)
            .setAutoCancel(true)
            .setContentIntent(abrirApp())
            .build()
        try { NotificationManagerCompat.from(this).notify(ID_CONCLUIDO, n) } catch (_: SecurityException) {}
    }

    override fun onDestroy() {
        handler.removeCallbacksAndMessages(null)
        trava?.takeIf { it.isHeld }?.release()
        super.onDestroy()
    }

    companion object {
        const val CANAL_PROGRESSO = "progresso"
        const val CANAL_CONCLUIDO = "concluido"
        const val ID_PROGRESSO = 1
        const val ID_CONCLUIDO = 2

        fun criarCanais(context: Context) {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
            val nm = context.getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(NotificationChannel(CANAL_PROGRESSO, "Downloads em andamento",
                NotificationManager.IMPORTANCE_LOW))
            nm.createNotificationChannel(NotificationChannel(CANAL_CONCLUIDO, "Downloads concluídos",
                NotificationManager.IMPORTANCE_DEFAULT))
        }
    }
}
