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
    var miniatura: String? = null
    var tituloFixo = false // canal inteiro do Telegram: o título não vira o de cada post
    @Volatile var parar = false
    val trecho get() = ajustes.optJSONObject("corte")?.let { it.optString("inicio").isNotEmpty() || it.optString("fim").isNotEmpty() } == true

    val ativo get() = estado == "fila" || estado == "baixando" || estado == "processando"

    @Synchronized
    fun json(completo: Boolean = false): JSONObject = JSONObject().apply {
        put("id", id); put("url", url); put("modo", modo); put("titulo", titulo); put("estado", estado)
        put("porcentagem", porcentagem.toDouble()); put("velocidade", velocidade); put("eta", eta)
        put("tamanho", tamanho); put("tamanhoTexto", tamanhoTexto); put("parte", parte)
        put("erro", erro); put("detalhe", detalhe); put("arquivos", JSONArray(arquivos)); put("criado", criado)
        put("miniatura", miniatura); put("trecho", trecho)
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
            miniatura = o.optString("miniatura").takeIf { !o.isNull("miniatura") && it.startsWith("http") }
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
                it.arquivos.clear(); it.uris.clear(); it.tamanho = null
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

