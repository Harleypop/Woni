package com.sharkdownloader.app

import android.Manifest
import android.annotation.SuppressLint
import android.app.Activity
import android.app.DownloadManager
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Toast
import org.json.JSONArray
import org.json.JSONObject

class MainActivity : Activity() {
    private lateinit var web: WebView
    @Volatile private var linkRecebido: String? = null
    private var escolhaArquivo: ValueCallback<Array<Uri>>? = null

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        ServicoDownload.criarCanais(this)
        web = WebView(this).apply {
            setBackgroundColor(Color.TRANSPARENT)
            settings.javaScriptEnabled = true
            settings.domStorageEnabled = true // ajustes ficam no localStorage
            settings.allowFileAccess = false
            addJavascriptInterface(Ponte(), "ponte")
            // <input type="file"> da aba Cortar: abre o seletor do Android e guarda o arquivo para o ffmpeg.
            webChromeClient = object : WebChromeClient() {
                override fun onShowFileChooser(view: WebView, callback: ValueCallback<Array<Uri>>,
                                               params: FileChooserParams): Boolean {
                    escolhaArquivo?.onReceiveValue(null)
                    escolhaArquivo = callback
                    val pedido = Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE)
                        .setType("*/*").putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("video/*", "audio/*"))
                    return try {
                        @Suppress("DEPRECATION")
                        startActivityForResult(Intent.createChooser(pedido, "Escolher vídeo"), ESCOLHER_ARQUIVO)
                        true
                    } catch (_: Exception) {
                        escolhaArquivo = null
                        false
                    }
                }
            }
            webViewClient = object : WebViewClient() {
                // Links externos abrem no navegador, nunca dentro do app.
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    startActivity(Intent(Intent.ACTION_VIEW, request.url))
                    return true
                }
            }
        }
        setContentView(web)
        receber(intent)
        web.loadUrl("file:///android_asset/index.html")
        if (Build.VERSION.SDK_INT >= 33 &&
            checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        }
        if (Build.VERSION.SDK_INT <= 28 &&
            checkSelfPermission(Manifest.permission.WRITE_EXTERNAL_STORAGE) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(Manifest.permission.WRITE_EXTERNAL_STORAGE), 2)
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        @Suppress("DEPRECATION")
        super.onActivityResult(requestCode, resultCode, data)
        if (requestCode != ESCOLHER_ARQUIVO) return
        val uri = if (resultCode == RESULT_OK) data?.data else null
        if (uri != null) Cortador.escolhido = uri
        escolhaArquivo?.onReceiveValue(if (uri != null) arrayOf(uri) else null)
        escolhaArquivo = null
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        receber(intent)
        web.evaluateJavascript("window.linkRecebido && window.linkRecebido()", null)
    }

    /** "Compartilhar → Woni": pega o primeiro link do texto compartilhado. */
    private fun receber(intent: Intent?) {
        if (intent?.action != Intent.ACTION_SEND) return
        val texto = intent.getStringExtra(Intent.EXTRA_TEXT) ?: return
        linkRecebido = Regex("""https?://\S+""").find(texto)?.value
    }

    override fun onResume() {
        super.onResume()
        web.evaluateJavascript("window.voltou && window.voltou()", null)
    }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() {
        web.evaluateJavascript("window.voltar ? window.voltar() : false") { tratado ->
            if (tratado != "true") @Suppress("DEPRECATION") super.onBackPressed()
        }
    }

    companion object {
        private const val ESCOLHER_ARQUIVO = 10
    }

    private fun ids(json: String): List<String> = try {
        JSONArray(json).let { a -> List(a.length()) { a.getString(it) } }
    } catch (_: Exception) {
        emptyList()
    }

    /** Funções que a interface (index.html) chama como window.ponte.*. */
    inner class Ponte {
        @JavascriptInterface
        fun info(): String = JSONObject().apply {
            put("versao", packageManager.getPackageInfo(packageName, 0).versionName)
            put("ytdlp", Motor.versao ?: "")
            put("pronto", Motor.pronto)
            put("erro", Motor.erro)
            put("atualizando", Motor.atualizando)
            put("mensagem", Motor.mensagemAtualizacao)
            put("pasta", "Download/${Publicador.SUBPASTA}")
        }.toString()

        /** Procura no GitHub uma versão nova do app (roda fora da thread principal). */
        @JavascriptInterface
        fun procurarAtualizacao(): String = try {
            val con = java.net.URL("https://api.github.com/repos/Harleypop/woni/releases?per_page=30")
                .openConnection() as java.net.HttpURLConnection
            con.connectTimeout = 10000; con.readTimeout = 15000
            con.setRequestProperty("Accept", "application/vnd.github+json")
            con.setRequestProperty("User-Agent", "Woni-Android")
            val lista = JSONArray(con.inputStream.bufferedReader().use { it.readText() })
            val atual = packageManager.getPackageInfo(packageName, 0).versionName ?: ""
            val numAtual = atual.substringAfterLast('.').toIntOrNull() ?: 0
            var achou: JSONObject? = null
            for (i in 0 until lista.length()) {
                val r = lista.getJSONObject(i)
                val tag = r.optString("tag_name")
                if (!tag.startsWith("android-v") || r.optBoolean("draft") || r.optBoolean("prerelease")) continue
                achou = r; break
            }
            if (achou == null) JSONObject().put("ok", true).put("nova", false).put("atual", atual).toString()
            else {
                val tag = achou.getString("tag_name")
                val num = tag.substringAfterLast('.').toIntOrNull() ?: 0
                val abi = if (Build.SUPPORTED_ABIS.firstOrNull() == "armeabi-v7a") "armeabi-v7a" else "arm64-v8a"
                var apk = achou.optString("html_url")
                val assets = achou.optJSONArray("assets") ?: JSONArray()
                for (j in 0 until assets.length()) {
                    val a = assets.getJSONObject(j)
                    if (a.optString("name").contains(abi)) apk = a.optString("browser_download_url")
                }
                JSONObject().put("ok", true).put("nova", num > numAtual).put("atual", atual)
                    .put("versao", tag.removePrefix("android-v")).put("url", apk).toString()
            }
        } catch (e: Exception) {
            JSONObject().put("ok", false).put("erro", e.message ?: "sem conexão").toString()
        }

        @JavascriptInterface
        fun tarefas(): String = Gerenciador.lista()

        @JavascriptInterface
        fun baixar(url: String, modo: String, ajustes: String): String {
            if (!Regex("""^https?://\S+$""", RegexOption.IGNORE_CASE).matches(url.trim()))
                return "Cole um link que comece com http:// ou https://"
            if (modo !in listOf("auto", "audio", "mudo")) return "modo inválido"
            val aj = try { JSONObject(ajustes) } catch (_: Exception) { JSONObject() }
            Gerenciador.baixar(url.trim(), modo, aj)
            return ""
        }

        /** Começa a ler o link assim que ele é colado: quando tocar em Baixar, o download já sai lendo pronto. */
        @JavascriptInterface
        fun preparar(url: String) {
            val u = url.trim()
            if (Regex("""^https?://\S+$""", RegexOption.IGNORE_CASE).matches(u)) Links.preparar(applicationContext, u)
        }

        /** Lê as qualidades do link em segundo plano e devolve em window.formatosProntos(url, json). */
        @JavascriptInterface
        fun formatos(url: String, ajustes: String) {
            val aj = try { JSONObject(ajustes) } catch (_: Exception) { JSONObject() }
            Thread {
                val r = try {
                    Formatos.listar(applicationContext, url.trim(), aj)
                } catch (e: Throwable) {
                    val msg = Erros.limpar(e.message ?: e.javaClass.simpleName)
                    JSONObject().put("erro", Erros.explicar(msg))
                }
                runOnUiThread {
                    web.evaluateJavascript("window.formatosProntos && window.formatosProntos(" +
                        JSONObject.quote(url) + "," + JSONObject.quote(r.toString()) + ")", null)
                }
            }.start()
        }

        /** Preferências que o app usa fora da tela (aviso ao terminar). */
        @JavascriptInterface
        fun preferencias(json: String) {
            val o = try { JSONObject(json) } catch (_: Exception) { return }
            getSharedPreferences("prefs", Context.MODE_PRIVATE).edit()
                .putBoolean("notificar", o.optBoolean("notificar", true)).apply()
        }

        @JavascriptInterface fun parar(json: String) = Gerenciador.parar(ids(json))
        @JavascriptInterface fun repetir(json: String) = Gerenciador.repetir(ids(json))
        @JavascriptInterface fun remover(json: String) = Gerenciador.remover(ids(json))
        @JavascriptInterface fun limpar() = Gerenciador.remover(null)

        @JavascriptInterface
        fun colar(): String {
            val cm = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
            return cm.primaryClip?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.coerceToText(this@MainActivity)?.toString() ?: ""
        }

        @JavascriptInterface
        fun linkCompartilhado(): String = (linkRecebido ?: "").also { linkRecebido = null }

        @JavascriptInterface
        fun abrir(id: String) = runOnUiThread {
            val t = Gerenciador.achar(id) ?: return@runOnUiThread
            val uri = Gerenciador.uri(id) ?: return@runOnUiThread aviso("Arquivo não encontrado.")
            val tipo = t.arquivos.firstOrNull()?.let { Publicador.mime(java.io.File(it)) } ?: "*/*"
            tentar(Intent(Intent.ACTION_VIEW).setDataAndType(uri, tipo).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))
        }

        @JavascriptInterface
        fun compartilhar(id: String) = runOnUiThread {
            val t = Gerenciador.achar(id) ?: return@runOnUiThread
            val uri = Gerenciador.uri(id) ?: return@runOnUiThread aviso("Arquivo não encontrado.")
            val tipo = t.arquivos.firstOrNull()?.let { Publicador.mime(java.io.File(it)) } ?: "*/*"
            val envio = Intent(Intent.ACTION_SEND).setType(tipo).putExtra(Intent.EXTRA_STREAM, uri)
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            tentar(Intent.createChooser(envio, "Compartilhar"))
        }

        @JavascriptInterface
        fun abrirLink(url: String) = runOnUiThread { tentar(Intent(Intent.ACTION_VIEW, Uri.parse(url))) }

        @JavascriptInterface
        fun abrirDownloads() = runOnUiThread {
            tentar(Intent(DownloadManager.ACTION_VIEW_DOWNLOADS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        }

        @JavascriptInterface
        fun atualizarYtdlp() = Motor.atualizar(applicationContext)

        /** Aba Cortar: salva o trecho do arquivo escolhido; o andamento chega em window.corteAndamento(json). */
        @JavascriptInterface
        fun cortar(inicio: Double, fim: Double, preciso: Boolean, som: Boolean, temVideo: Boolean) {
            if (Cortador.rodando) return
            Thread {
                Cortador.cortar(applicationContext, inicio, fim, preciso, som, temVideo) { r ->
                    runOnUiThread {
                        web.evaluateJavascript("window.corteAndamento && window.corteAndamento(" +
                            JSONObject.quote(r.toString()) + ")", null)
                    }
                }
            }.start()
        }

        @JavascriptInterface fun pararCorte() = Cortador.parar()

        @JavascriptInterface
        fun nomeEscolhido(): String = Cortador.escolhido?.let { Cortador.nome(this@MainActivity, it) } ?: ""

        @JavascriptInterface
        fun abrirCorte() = runOnUiThread {
            val uri = Cortador.ultimoSalvo ?: return@runOnUiThread aviso("Arquivo não encontrado.")
            val tipo = contentResolver.getType(uri) ?: "video/*"
            tentar(Intent(Intent.ACTION_VIEW).setDataAndType(uri, tipo).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION))
        }

        @JavascriptInterface
        fun compartilharCorte() = runOnUiThread {
            val uri = Cortador.ultimoSalvo ?: return@runOnUiThread aviso("Arquivo não encontrado.")
            val envio = Intent(Intent.ACTION_SEND).setType(contentResolver.getType(uri) ?: "video/*")
                .putExtra(Intent.EXTRA_STREAM, uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            tentar(Intent.createChooser(envio, "Compartilhar"))
        }

        @JavascriptInterface
        fun aviso(texto: String) = runOnUiThread { Toast.makeText(this@MainActivity, texto, Toast.LENGTH_SHORT).show() }

        @Volatile private var progressoApp = ""

        /** Baixa o APK da versão nova e abre o instalador do Android. */
        @JavascriptInterface
        fun instalarAtualizacao(url: String) {
            if (progressoApp.startsWith("baixando")) return
            progressoApp = "baixando 0"
            Thread {
                try {
                    val pasta = java.io.File(cacheDir, "atualizacao").apply { mkdirs() }
                    val apk = java.io.File(pasta, "Woni.apk")
                    var con = java.net.URL(url).openConnection() as java.net.HttpURLConnection
                    con.instanceFollowRedirects = true
                    con.connectTimeout = 15000; con.readTimeout = 30000
                    con.setRequestProperty("User-Agent", "Woni-Android")
                    val total = con.contentLengthLong
                    con.inputStream.use { ent ->
                        apk.outputStream().use { sai ->
                            val buf = ByteArray(64 * 1024); var lido = 0L
                            while (true) {
                                val n = ent.read(buf); if (n < 0) break
                                sai.write(buf, 0, n); lido += n
                                if (total > 0) progressoApp = "baixando " + (lido * 100 / total)
                            }
                        }
                    }
                    progressoApp = "pronto"
                    runOnUiThread { abrirInstalador(apk) }
                } catch (e: Exception) {
                    progressoApp = "erro " + (e.message ?: "")
                }
            }.start()
        }

        @JavascriptInterface
        fun progressoAtualizacao(): String = progressoApp

        private fun abrirInstalador(apk: java.io.File) {
            if (Build.VERSION.SDK_INT >= 26 && !packageManager.canRequestPackageInstalls()) {
                progressoApp = "permissao"
                tentar(Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:$packageName")))
                return
            }
            val uri = androidx.core.content.FileProvider.getUriForFile(this@MainActivity, "$packageName.arquivos", apk)
            tentar(Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
                .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK))
        }

        /** Depois de dar a permissão de instalar, o usuário toca de novo e abre o instalador com o APK já baixado. */
        @JavascriptInterface
        fun abrirInstaladorBaixado(): Boolean {
            val apk = java.io.File(java.io.File(cacheDir, "atualizacao"), "Woni.apk")
            if (!apk.exists()) return false
            runOnUiThread { abrirInstalador(apk) }
            return true
        }

        private fun tentar(intent: Intent) {
            try { startActivity(intent) } catch (_: Exception) { aviso("Nenhum app consegue abrir isso.") }
        }
    }
}
