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

    /** Reads the kit the player picked: the .zip as downloaded, or manifest.csv inside the extracted folder. */
    private fun kit(context: Context, uri: Uri): KrEnglishPatch.Kit {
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
    fun install(context: Context, uri: Uri, progress: KrEnglishPatch.Progress): String {
        val kit = kit(context, uri)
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
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri == null || busy) return@rememberLauncherForActivityResult
        busy = true
        status = "Reading the kit…"
        scope.launch {
            val line = withContext(Dispatchers.IO) {
                runCatching {
                    KrEnglish.install(context, uri) { done, total, what ->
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
    Surface(color = LauncherColors.surface, shape = RoundedCornerShape(16.dp),
        border = BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.35f))) {
        Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("ENGLISH PATCH", color = LauncherColors.gold, fontWeight = FontWeight.Bold, fontSize = 14.sp)
            Text(if (installed) "Installed: the game starts in English." else "Not installed: the game is in Japanese.",
                color = LauncherColors.textPrimary, fontSize = 13.sp)
            Text("Download the fan English patch kit by vrieza (GitHub: vrieza/kamen-rider-battride-war-genesis-english-patch, " +
                "the v102 kit), then pick its .zip here (or manifest.csv in its extracted folder). It is applied to your own " +
                "Japanese 1.02 game, folder or .pkg; nothing else is changed. Translation by vrieza, CC BY-NC-SA 4.0.",
                color = LauncherColors.textMuted, fontSize = 11.sp, lineHeight = 15.sp)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                ActionButton(if (busy) "WORKING…" else if (installed) "INSTALL AGAIN" else "INSTALL", primary = true,
                    modifier = Modifier.weight(1f)) {
                    if (!busy) picker.launch(arrayOf("application/zip", "application/x-zip-compressed", "text/csv",
                        "text/comma-separated-values", "text/plain", "application/octet-stream", "*/*"))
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
            status?.let { Text(it, color = LauncherColors.textMuted, fontSize = 12.sp, lineHeight = 16.sp) }
        }
    }
}
