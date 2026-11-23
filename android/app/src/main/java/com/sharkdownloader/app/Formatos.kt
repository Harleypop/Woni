package com.sharkdownloader.app

import com.yausername.youtubedl_android.YoutubeDL
import com.yausername.youtubedl_android.YoutubeDLRequest
import org.json.JSONArray
import org.json.JSONObject

/** Lê o link sem baixar: título, miniatura, duração e as qualidades com o tamanho aproximado. */
object Formatos {

    private fun num(o: JSONObject?, chave: String): Double? =
        if (o == null || !o.has(chave) || o.isNull(chave)) null else o.optDouble(chave).takeIf { !it.isNaN() }

    private fun txt(o: JSONObject?, chave: String): String? =
        if (o == null || !o.has(chave) || o.isNull(chave)) null else o.optString(chave)

    private fun semCodec(v: String?) = v == null || v == "none"

    /** Uma miniatura pequena (as maiores do YouTube passam de 1 MB). */
    fun miniatura(info: JSONObject): String? {
        if (txt(info, "extractor_key") == "Youtube") txt(info, "id")?.let { return "https://i.ytimg.com/vi/$it/mqdefault.jpg" }
        val thumbs = info.optJSONArray("thumbnails")
        var melhor: JSONObject? = null
        if (thumbs != null) for (i in 0 until thumbs.length()) {
            val t = thumbs.optJSONObject(i) ?: continue
            val w = num(t, "width") ?: continue
            if (txt(t, "url")?.startsWith("http") != true || w > 400) continue
            if (melhor == null || w > num(melhor, "width")!!) melhor = t
        }
        return txt(melhor, "url") ?: txt(info, "thumbnail")?.takeIf { it.startsWith("http") }
    }

    fun listar(url: String, aj: JSONObject): JSONObject {
        if (Telegram.eh(url)) return JSONObject().put("telegram", true)
        Motor.esperar()
        val req = YoutubeDLRequest(url)
        req.addOption("-J")
        req.addOption("--no-playlist")
        req.addOption("--flat-playlist")
        req.addOption("--no-warnings")
        val resposta = YoutubeDL.getInstance().execute(req, "formatos-${System.nanoTime()}") { _, _, _ -> }
        val info = JSONObject(resposta.out.trim().lines().last { it.startsWith("{") })

        val base = JSONObject().put("titulo", txt(info, "title") ?: url).put("miniatura", miniatura(info))
            .put("duracao", num(info, "duration"))
        if (txt(info, "_type") == "playlist" || info.has("entries")) {
            val n = num(info, "playlist_count")?.toInt() ?: info.optJSONArray("entries")?.length() ?: 0
            return base.put("playlist", n).put("opcoes", JSONArray())
        }

        val formatos = info.optJSONArray("formats") ?: JSONArray()
        val lista = (0 until formatos.length()).mapNotNull { formatos.optJSONObject(it) }
        val dur = num(info, "duration") ?: 0.0
        fun tamanho(f: JSONObject): Long? {
            var t = num(f, "filesize") ?: num(f, "filesize_approx")
            if (t == null && num(f, "tbr") != null && dur > 0) t = num(f, "tbr")!! * 1000 / 8 * dur
            return t?.toLong()
        }
        fun hls(f: JSONObject) = (txt(f, "protocol") ?: "").startsWith("m3u8")

        val audios = lista.filter { semCodec(txt(it, "vcodec")) && !semCodec(txt(it, "acodec")) }
        val melhorAudio = audios.maxByOrNull { num(it, "abr") ?: num(it, "tbr") ?: 0.0 }
        val preferido = when (aj.optString("codec", "h264")) {
            "av1" -> listOf("av01"); "vp9" -> listOf("vp9", "vp09"); else -> listOf("avc", "h264")
        }
        val porAltura = java.util.TreeMap<Int, JSONObject>(Comparator.reverseOrder())
        for (f in lista) {
            val altura = num(f, "height")?.toInt() ?: continue
            if (semCodec(txt(f, "vcodec")) || txt(f, "ext") == "mhtml") continue
            // prefere o arquivo direto ao HLS quando os dois existem
            if (hls(f) && lista.any { num(it, "height")?.toInt() == altura && !hls(it) }) continue
            fun chave(g: JSONObject) = Pair(if (preferido.any { (txt(g, "vcodec") ?: "").startsWith(it) }) 1 else 0,
                num(g, "tbr") ?: 0.0)
            val atual = porAltura[altura]
            if (atual == null || compareValuesBy(chave(f), chave(atual), { it.first }, { it.second }) > 0) porAltura[altura] = f
        }

        val opcoes = JSONArray()
        for ((altura, f) in porAltura) {
            val soVideo = semCodec(txt(f, "acodec"))
            var total = tamanho(f)
            val ta = melhorAudio?.let { tamanho(it) }
            if (soVideo && total != null && ta != null) total += ta
            val codec = (txt(f, "vcodec") ?: "").substringBefore('.').replace("avc1", "h264").replace("av01", "av1")
            val fps = num(f, "fps")?.takeIf { it > 30 }?.let { " ${it.toInt()}fps" } ?: ""
            val id = txt(f, "format_id")
            opcoes.put(JSONObject().put("tipo", "video").put("rotulo", "${altura}p$fps").put("detalhe", codec)
                .put("format", if (soVideo) "$id+bestaudio/$id" else id).put("formatMudo", id).put("tamanho", total))
        }
        if (melhorAudio != null) {
            val abr = num(melhorAudio, "abr")
            opcoes.put(JSONObject().put("tipo", "audio").put("rotulo", "só áudio")
                .put("detalhe", abr?.let { "${it.toInt()} kbps" } ?: (txt(melhorAudio, "acodec") ?: ""))
                .put("format", txt(melhorAudio, "format_id")).put("tamanho", tamanho(melhorAudio)))
        }
        return base.put("opcoes", opcoes)
    }
}
