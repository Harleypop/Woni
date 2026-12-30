package com.sharkdownloader.app

import android.content.ContentValues
import android.content.Context
import android.media.MediaScannerConnection
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.provider.MediaStore
import android.webkit.MimeTypeMap
import java.io.File
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/** Roda o ffmpeg que vem com o youtubedl-android (usado no modo mudo). */
object Ffmpeg {
    private var binario: File? = null
    private var bibliotecas: String? = null

    private fun localizar(context: Context) {
        if (binario != null) return
        val nativo = File(context.applicationInfo.nativeLibraryDir)
        binario = File(nativo, "libffmpeg.so").takeIf { it.exists() }
            ?: throw IllegalStateException("ffmpeg não encontrado no aparelho")
        // As bibliotecas do ffmpeg (libavcodec, librubberband…) e as que elas usam (libc++_shared.so,
        // que fica no pacote do python) são descompactadas pelo youtubedl-android: entram todas as pastas com .so.
        val pastas = mutableListOf(nativo.absolutePath)
        context.noBackupFilesDir.walkTopDown().maxDepth(8)
            .filter { it.isFile && it.name.contains(".so") }
            .map { it.parentFile!!.absolutePath }
            .distinct()
            .sortedByDescending { if (it.contains("ffmpeg")) 0 else 1 }  // add(0): as do ffmpeg ficam na frente
            .forEach { pastas.add(0, it) }
        bibliotecas = pastas.joinToString(":")
    }

    /** Abre o ffmpeg e devolve o processo (a aba Cortar lê o andamento e pode parar no meio). */
    fun iniciar(context: Context, argumentos: List<String>): Process {
        localizar(context)
        return ProcessBuilder(listOf(binario!!.absolutePath) + argumentos)
            .apply { environment()["LD_LIBRARY_PATH"] = bibliotecas!! }
            .start()
    }

    fun rodar(context: Context, argumentos: List<String>) {
        localizar(context)
        val processo = ProcessBuilder(listOf(binario!!.absolutePath) + argumentos)
            .redirectErrorStream(true)
            .apply { environment()["LD_LIBRARY_PATH"] = bibliotecas!! }
            .start()
        val saida = processo.inputStream.bufferedReader().readText()
        if (processo.waitFor() != 0) {
            throw IllegalStateException("ffmpeg: " + saida.trim().takeLast(300))
        }
    }
}

/** Copia o arquivo pronto para Download/Woni, onde aparece no gerenciador de arquivos e na galeria. */
object Publicador {
    const val SUBPASTA = "Woni"

    fun mime(arquivo: File): String =
        MimeTypeMap.getSingleton().getMimeTypeFromExtension(arquivo.extension.lowercase())
            ?: when (arquivo.extension.lowercase()) {
                "mkv" -> "video/x-matroska"; "opus" -> "audio/ogg"; "m4a" -> "audio/mp4"
                else -> "application/octet-stream"
            }

    fun salvar(context: Context, arquivo: File): Uri {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            val valores = ContentValues().apply {
                put(MediaStore.Downloads.DISPLAY_NAME, arquivo.name)
                put(MediaStore.Downloads.MIME_TYPE, mime(arquivo))
                put(MediaStore.Downloads.RELATIVE_PATH, "${Environment.DIRECTORY_DOWNLOADS}/$SUBPASTA")
                put(MediaStore.Downloads.IS_PENDING, 1)
            }
            val resolver = context.contentResolver
            val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, valores)
                ?: throw IllegalStateException("Não deu para criar o arquivo em Download.")
            resolver.openOutputStream(uri)!!.use { saida -> arquivo.inputStream().use { it.copyTo(saida) } }
            valores.clear()
            valores.put(MediaStore.Downloads.IS_PENDING, 0)
            resolver.update(uri, valores, null, null)
            return uri
        }
        // Android 9 ou anterior: grava direto na pasta e avisa a galeria.
        @Suppress("DEPRECATION")
        val pasta = File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), SUBPASTA)
        pasta.mkdirs()
        var destino = File(pasta, arquivo.name)
        var n = 1
        while (destino.exists()) destino = File(pasta, "${arquivo.nameWithoutExtension} ($n).${arquivo.extension}").also { n++ }
        arquivo.copyTo(destino)
        var resultado: Uri = Uri.fromFile(destino)
        val pronto = CountDownLatch(1)
        MediaScannerConnection.scanFile(context, arrayOf(destino.absolutePath), arrayOf(mime(destino))) { _, uri ->
            if (uri != null) resultado = uri
            pronto.countDown()
        }
        pronto.await(5, TimeUnit.SECONDS)
        return resultado
    }
}

/** Erros comuns do yt-dlp explicados em português. A mensagem original fica no "detalhe". */
object Erros {
    private val explicacoes = listOf(
        listOf("ffmpeg não encontrado", "ffmpeg not found", "ffprobe and ffmpeg") to
            "O ffmpeg não carregou neste aparelho. Feche e abra o app; se continuar, me avise.",
        listOf("private video", "video is private", "this post is private") to
            "Vídeo ou post privado. Por enquanto o app não usa a sua conta para baixar.",
        listOf("confirm your age", "age-restricted", "age restricted", "inappropriate for some users") to
            "Vídeo com restrição de idade. Por enquanto o app não usa a sua conta para baixar.",
        listOf("not a bot") to
            "O YouTube pediu para confirmar que você não é um robô. Tente de novo mais tarde ou atualize o yt-dlp em Ajustes.",
        listOf("login required", "requires authentication", "log in", "login to view", "sign in to") to
            "Esse conteúdo pede login. Por enquanto o app não usa a sua conta para baixar.",
        listOf("unsupported url") to "Esse link não é de um site suportado, ou não aponta para um vídeo.",
        listOf("not available in your country", "geo restrict", "geo-restrict", "blocked it in your country") to
            "Esse vídeo está bloqueado na sua região.",
        listOf("video unavailable", "is unavailable", "has been removed", "no longer available", "does not exist",
            "http error 404", "not found") to
            "Vídeo indisponível: foi removido, o link está errado ou a conta é privada.",
        listOf("there's no video", "no video could be found", "no video formats", "no media found") to
            "Não há vídeo nesse link.",
        listOf("http error 429", "too many requests", "rate-limit", "rate limit") to
            "O site limitou os downloads por excesso de pedidos. Espere alguns minutos e tente de novo.",
        listOf("requested format is not available") to
            "Essa qualidade ou formato não existe para esse vídeo. Tente \"máx\" ou outro codec em Ajustes.",
        listOf("getaddrinfo", "failed to resolve", "name or service not known", "timed out", "connection reset",
            "network is unreachable", "no route to host", "connection refused", "unable to connect",
            "no address associated") to
            "Sem conexão com o site. Confira a internet e tente de novo.",
        listOf("http error 403", "forbidden") to
            "O site recusou o download. Atualize o yt-dlp em Ajustes e tente de novo.",
        listOf("unable to extract", "unable to download", "nsig extraction", "signature extraction") to
            "O site mudou e o yt-dlp não conseguiu ler a página. Atualize o yt-dlp em Ajustes e tente de novo.",
        listOf("no space left", "enospc") to "O armazenamento do celular está cheio.",
    )

    fun limpar(msg: String): String {
        // A exceção traz toda a saída de erro; o que importa é a última linha com ERROR.
        val linhas = msg.lines().map { it.trim() }.filter { it.isNotEmpty() }
        val erro = linhas.lastOrNull { it.startsWith("ERROR:") } ?: linhas.lastOrNull() ?: msg
        return erro.removePrefix("ERROR:").trim()
    }

    fun explicar(msg: String): String {
        val baixo = msg.lowercase()
        return explicacoes.firstOrNull { (chaves, _) -> chaves.any { it in baixo } }?.second ?: msg
    }
}
