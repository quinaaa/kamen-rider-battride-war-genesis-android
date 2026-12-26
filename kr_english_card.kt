package com.gow3.android.feature.mods

// SPDX-License-Identifier: GPL-2.0-or-later
// Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
// kr-english (2026-12-25): the ENGLISH PATCH card on the Patch tab (KrEnglishCard_kr.kt, written by kr_launcher.py from
// kr_english_card.kt). The player picks the fan patch kit they downloaded (vrieza's, its .zip or its manifest.csv); the
// launcher applies it to the player's own game (folder or .pkg) into files/kr_mods (data/session/KrEnglishPatch.java),
// which the game then reads over its own files (Gow3Prepare kr-mods, runtime kr-android-overlay).

import com.gow3.android.core.settings.GamePrefs
import com.gow3.android.data.session.KrEnglishPatch
import com.gow3.android.ui.components.ActionButton
import com.gow3.android.ui.components.LauncherColors

import android.content.Context
import android.net.Uri
import android.os.Environment
import android.provider.DocumentsContract
import android.provider.OpenableColumns
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import io.github.dezer04.b4s.pkg.OverlayFs
import io.github.dezer04.b4s.pkg.PkgFileSystem
import io.github.dezer04.b4s.pkg.PkgFs
import java.io.File
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

internal object KrEnglish {
    fun modsDir(context: Context): File = File(context.filesDir, "kr_mods")

    // kr-english-dl (2026-12-25): DOWNLOAD & INSTALL takes the kit from vrieza's own GitHub releases (the latest release's
    // asset for game 1.02, "...-v102.zip"; the v1.0.0 one if GitHub's API cannot be read), on the player's phone, as
    // the player would download it. Nothing is hosted by this port. The kit's checksums are checked as for a picked file.
    const val REPO = "vrieza/kamen-rider-battride-war-genesis-english-patch"
    private const val FALLBACK =
        "https://github.com/$REPO/releases/download/v1.0.0/battride-war-genesis-english-v1.0.0-v102.zip"

    private fun open(url: String): java.net.HttpURLConnection {
        val c = java.net.URL(url).openConnection() as java.net.HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 30000; c.instanceFollowRedirects = true
        c.setRequestProperty("User-Agent", "KamenRiderBattrideWarGenesis-Android")
        return c
    }

    private fun assetUrl(): String = try {
        val c = open("https://api.github.com/repos/$REPO/releases/latest")
        c.setRequestProperty("Accept", "application/vnd.github+json")
        val body = c.inputStream.use { it.readBytes().toString(Charsets.UTF_8) }
        val assets = org.json.JSONObject(body).getJSONArray("assets")
        (0 until assets.length()).map { assets.getJSONObject(it) }
            .firstOrNull { it.getString("name").endsWith("-v102.zip", ignoreCase = true) }
            ?.getString("browser_download_url")?.takeIf { it.startsWith("https://github.com/$REPO/") } ?: FALLBACK
    } catch (_: Exception) { FALLBACK }

    /** Downloads the kit for game 1.02 from vrieza's releases. */
    fun download(progress: (String) -> Unit): KrEnglishPatch.Kit {
        val url = assetUrl()
        progress("Downloading the kit from github.com/$REPO…")
        val c = open(url)
        val code = try { c.responseCode } catch (e: Exception) {
            throw KrEnglishPatchFailure("No connection to GitHub. Check the internet and try again. (${e.message})")
        }
        if (code != 200) throw KrEnglishPatchFailure("GitHub answered $code for the kit. Try again later, or pick a kit you downloaded (FROM FILE).")
        val total = c.contentLengthLong
        val bytes = java.io.ByteArrayOutputStream()
        c.inputStream.use { input ->
            val buf = ByteArray(64 shl 10)
            var done = 0L; var shown = -1L
            while (true) {
                val n = input.read(buf); if (n < 0) break
                bytes.write(buf, 0, n); done += n
                if (done > (200L shl 20)) throw KrEnglishPatchFailure("The download is larger than the kit can be.")
                val mb = done shr 20
                if (mb != shown) { shown = mb; progress(if (total > 0) "Downloading the kit… $mb / ${total shr 20} MB" else "Downloading the kit… $mb MB") }
            }
        }
        progress("Reading the kit…")
        return java.io.ByteArrayInputStream(bytes.toByteArray()).use { KrEnglishPatch.readZip(it) }
    }

    /** Reads the kit the player picked: the .zip as downloaded, or manifest.csv inside the extracted folder. */
    fun kit(context: Context, uri: Uri): KrEnglishPatch.Kit {
        val name = displayName(context, uri) ?: ""
        if (name.endsWith(".zip", ignoreCase = true)) {
            return context.contentResolver.openInputStream(uri)?.use { KrEnglishPatch.readZip(it) }
                ?: throw KrEnglishPatchFailure("The zip could not be opened.")
        }
        if (name.equals("manifest.csv", ignoreCase = true)) {
            val dir = pathOf(context, uri)?.parentFile
                ?: throw KrEnglishPatchFailure("The kit's folder could not be found from this file. Pick the kit's .zip instead.")
            return KrEnglishPatch.readFolder(dir)
        }
        throw KrEnglishPatchFailure("Pick the English patch kit: its .zip, or manifest.csv inside its folder.")
    }

    /** Applies the kit to the game the launcher has (the .pkg files, or the game folder with its update folder). */
    fun install(context: Context, kit: KrEnglishPatch.Kit, progress: KrEnglishPatch.Progress): String {
        val prefs = GamePrefs(context)
        val gameDir = prefs.gameDir()?.let(::File) ?: throw KrEnglishPatchFailure("Load the game first (folder or .pkg).")
        val app0 = File(context.filesDir, "bsr_pkg/app0")
        val chosen = context.getSharedPreferences("bsr_pkg", Context.MODE_PRIVATE)
        val basePath = chosen.getString("base", null)
        if (gameDir.path == app0.path && File(app0, ".bsr-pkg").isFile && basePath != null) {
            var base: PkgFileSystem? = null
            var update: PkgFileSystem? = null
            try {
                base = PkgFileSystem.open(File(basePath))
                val updatePath = chosen.getString("update", null)?.takeIf { File(it).isFile }
                if (updatePath != null) update = PkgFileSystem.open(File(updatePath))
                val game: PkgFs = if (update != null) OverlayFs(base, update, false) else base
                return KrEnglishPatch.apply(kit, { path ->
                    val node = game.stat(path)
                    if (node == null || node.isDirectory) null else game.openStream(node).use { KrEnglishPatch.readAll(it, 64 shl 20) }
                }, modsDir(context), progress)
            } finally {
                try { update?.close() } catch (_: Exception) {}
                try { base?.close() } catch (_: Exception) {}
            }
        }
        val updateDir = prefs.updateDir()?.let(::File)
        return KrEnglishPatch.apply(kit, { path ->
            val file = listOfNotNull(updateDir?.let { File(it, path) }, File(gameDir, path)).firstOrNull { it.isFile }
            file?.readBytes()
        }, modsDir(context), progress)
    }

    private fun displayName(context: Context, uri: Uri): String? = try {
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
            if (c.moveToFirst()) c.getString(0) else null
        }
    } catch (_: Exception) { null } ?: uri.lastPathSegment?.substringAfterLast('/')

    /** The file behind a picked document, for a kit folder on the phone's storage (the launcher reads storage by path). */
    private fun pathOf(context: Context, uri: Uri): File? {
        val candidates = mutableListOf<File>()
        try {
            if (uri.scheme == "file") uri.path?.let { candidates.add(File(it)) }
            if (DocumentsContract.isDocumentUri(context, uri)) {
                val id = DocumentsContract.getDocumentId(uri)
                when {
                    id.startsWith("raw:") -> candidates.add(File(id.removePrefix("raw:")))
                    uri.authority == "com.android.externalstorage.documents" -> {
                        val colon = id.indexOf(':')
                        val volume = if (colon < 0) id else id.substring(0, colon)
                        val rest = if (colon < 0) "" else id.substring(colon + 1)
                        val base = if ("primary".equals(volume, ignoreCase = true)) Environment.getExternalStorageDirectory()
                        else File("/storage/$volume")
                        candidates.add(File(base, rest))
                    }
                }
            }
        } catch (_: Exception) {
        }
        return candidates.firstOrNull { it.isFile && it.canRead() }
    }
}

internal class KrEnglishPatchFailure(message: String) : Exception(message)

@Composable
internal fun KrEnglishPatchCard() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var installed by remember { mutableStateOf(KrEnglishPatch.installed(KrEnglish.modsDir(context))) }
    var busy by remember { mutableStateOf(false) }
    var status by remember { mutableStateOf<String?>(null) }
    fun startInstall(getKit: () -> KrEnglishPatch.Kit) {
        if (busy) return
        busy = true
        status = "Reading the kit…"
        scope.launch {
            val line = withContext(Dispatchers.IO) {
                runCatching {
                    KrEnglish.install(context, getKit()) { done, total, what ->
                        scope.launch(Dispatchers.Main) { status = "$what ($done/$total)" }
                    }
                }.fold({ it }, { it.message ?: it.toString() })
            }
            status = line
            installed = KrEnglishPatch.installed(KrEnglish.modsDir(context))
            busy = false
            // kr-english2: a clear notice when it is done (the status line alone was easy to miss)
            if (installed && line.startsWith("English patch installed")) {
                android.app.AlertDialog.Builder(context)
                    .setTitle("English patch installed")
                    .setMessage("The patch was applied to your game and checked. Kamen Rider Battride War Genesis now starts " +
                        "in English.\n\nTo go back to Japanese: Patch tab, ENGLISH PATCH, REMOVE.\n\nTranslation by vrieza " +
                        "(CC BY-NC-SA 4.0).")
                    .setPositiveButton("OK", null)
                    .show()
            } else {
                android.app.AlertDialog.Builder(context)
                    .setTitle("English patch not installed")
                    .setMessage(line)
                    .setPositiveButton("OK", null)
                    .show()
            }
        }
    }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) startInstall { KrEnglish.kit(context, uri) }
    }
    Surface(color = LauncherColors.surface, shape = RoundedCornerShape(16.dp),
        border = BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.35f))) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("ENGLISH PATCH", color = LauncherColors.gold, fontWeight = FontWeight.Bold, fontSize = 14.sp)
            Text(if (installed) "Installed: the game starts in English." else "Not installed: the game is in Japanese.",
                color = LauncherColors.textPrimary, fontSize = 13.sp)
            Text("DOWNLOAD & INSTALL gets the fan English patch kit by vrieza from its GitHub page " +
                "(github.com/${KrEnglish.REPO}, the kit for 1.02) and applies it to your own Japanese 1.02 game, " +
                "folder or .pkg; every file is checked first. No internet? FROM FILE takes a kit you downloaded (its .zip). " +
                "Translation by vrieza, CC BY-NC-SA 4.0.",
                color = LauncherColors.textMuted, fontSize = 11.sp, lineHeight = 15.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                ActionButton(if (busy) "WORKING…" else if (installed) "DOWNLOAD AGAIN" else "DOWNLOAD & INSTALL", primary = true,
                    modifier = Modifier.weight(1f)) {
                    startInstall { KrEnglish.download { line -> scope.launch(Dispatchers.Main) { status = line } } }
                }
                if (installed) {
                    ActionButton("REMOVE", primary = false, modifier = Modifier.weight(1f)) {
                        if (busy) return@ActionButton
                        busy = true
                        scope.launch {
                            withContext(Dispatchers.IO) { KrEnglishPatch.remove(KrEnglish.modsDir(context)) }
                            installed = KrEnglishPatch.installed(KrEnglish.modsDir(context))
                            status = "Removed: the game starts in Japanese again."
                            busy = false
                            android.widget.Toast.makeText(context, "English patch removed: the game is in Japanese again.",
                                android.widget.Toast.LENGTH_LONG).show()
                        }
                    }
                }
            }
            if (!busy) Text("FROM FILE: pick a kit you downloaded", color = LauncherColors.gold.copy(alpha = 0.8f), fontSize = 11.sp,
                modifier = Modifier.clickable {
                    picker.launch(arrayOf("application/zip", "application/x-zip-compressed", "text/csv",
                        "text/comma-separated-values", "text/plain", "application/octet-stream", "*/*"))
                }.padding(vertical = 4.dp))
            status?.let { Text(it, color = LauncherColors.textMuted, fontSize = 12.sp, lineHeight = 16.sp) }
        }
    }
}
