package com.gow3.android.feature.about

// SPDX-License-Identifier: GPL-2.0-or-later
// Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
// kr-update (2026-12-25): the UPDATE card on About (KrUpdateCard_kr.kt, written by kr_launcher.py from kr_update_card.kt).
// A release build (versionName "0.1.1" and so on, from DW8_VERSION) asks this port's own GitHub releases, once each
// time About is opened, which version is the latest. When it is newer, DOWNLOAD & INSTALL downloads the new APK from
// that release (as the English patch card does with its kit) and opens Android's installer for it, over this one
// (settings and saves stay; Android asks once to allow installs from this app). Personal and test builds
// (versionName "1.0-kr-...") are not compared: they only offer the releases page.

import com.gow3.android.BuildConfig
import com.gow3.android.ui.components.GlowCard
import com.gow3.android.ui.components.LauncherColors

import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

internal object KrUpdate {
    const val REPO = "quinaaa/kamen-rider-battride-war-genesis-android"
    const val PAGE = "https://github.com/$REPO/releases"

    /** "0.1.1" for a release build, null for a personal or test build. */
    val current: String? = BuildConfig.VERSION_NAME.removePrefix("v").takeIf { Regex("""\d+(\.\d+){1,3}""").matches(it) }

    /** kr-update-quina: the release a personal (quina) build was made after (KrBuild.BASE, from kr_launcher.py). Such a
     *  build holds the recomp module made from the game's code, so it is never on GitHub: it is only told that a newer
     *  release is out, and gets its own update from Quina. */
    val personalBase: String? = if (current == null && BuildConfig.APPLICATION_ID.endsWith(".quina"))
        KrBuild.BASE.takeIf { it.isNotEmpty() } else null

    class Latest(val version: String, val apkUrl: String?, val pageUrl: String)

    fun newer(a: String, b: String): Boolean {
        val x = a.split('.').map { it.toIntOrNull() ?: 0 }
        val y = b.split('.').map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(x.size, y.size)) {
            val p = x.getOrElse(i) { 0 }; val q = y.getOrElse(i) { 0 }
            if (p != q) return p > q
        }
        return false
    }

    /** The latest release of this port on GitHub (its tag, its .apk and its page). */
    fun latest(): Latest {
        val c = java.net.URL("https://api.github.com/repos/$REPO/releases/latest").openConnection() as java.net.HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 20000
        c.setRequestProperty("Accept", "application/vnd.github+json")
        c.setRequestProperty("User-Agent", "KamenRiderBattrideWarGenesis-Android")
        if (c.responseCode != 200) throw java.io.IOException("GitHub answered ${c.responseCode}")
        val json = org.json.JSONObject(c.inputStream.use { it.readBytes().toString(Charsets.UTF_8) })
        val tag = json.getString("tag_name").removePrefix("v")
        val assets = json.optJSONArray("assets")
        val apk = assets?.let { a -> (0 until a.length()).map { a.getJSONObject(it) } }
            ?.firstOrNull { it.getString("name").endsWith(".apk", ignoreCase = true) && !it.getString("name").contains("quina") }
            ?.getString("browser_download_url")?.takeIf { it.startsWith("https://github.com/$REPO/") }
        val page = json.optString("html_url").takeIf { it.startsWith("https://github.com/$REPO/") } ?: PAGE
        return Latest(tag, apk, page)
    }

    /** Downloads the release's APK into cache/share (the folder the app's FileProvider shares). */
    fun download(context: android.content.Context, url: String, progress: (String) -> Unit): java.io.File {
        val dir = java.io.File(context.cacheDir, "share").apply { mkdirs() }
        val out = java.io.File(dir, "kr-update.apk")
        val tmp = java.io.File(dir, "kr-update.apk.part")
        val c = java.net.URL(url).openConnection() as java.net.HttpURLConnection
        c.connectTimeout = 15000; c.readTimeout = 30000; c.instanceFollowRedirects = true
        c.setRequestProperty("User-Agent", "KamenRiderBattrideWarGenesis-Android")
        if (c.responseCode != 200) throw java.io.IOException("GitHub answered ${c.responseCode} for the APK")
        val total = c.contentLengthLong
        c.inputStream.use { input ->
            tmp.outputStream().use { o ->
                val buf = ByteArray(256 shl 10)
                var done = 0L; var shown = -1L
                while (true) {
                    val n = input.read(buf); if (n < 0) break
                    o.write(buf, 0, n); done += n
                    val mb = done shr 20
                    if (mb != shown) { shown = mb; progress(if (total > 0) "Downloading… $mb / ${total shr 20} MB" else "Downloading… $mb MB") }
                }
            }
        }
        val head = tmp.inputStream().use { val b = ByteArray(2); it.read(b); b }
        if (tmp.length() < (1L shl 20) || head[0] != 'P'.code.toByte() || head[1] != 'K'.code.toByte() ||
            (total > 0 && tmp.length() != total)) {
            tmp.delete(); throw java.io.IOException("the download is not a complete APK")
        }
        out.delete(); tmp.renameTo(out)
        return out
    }

    /** Opens Android's installer for the downloaded APK (after the one-time "install unknown apps" permission). */
    fun install(context: android.content.Context, apk: java.io.File): Boolean {
        if (android.os.Build.VERSION.SDK_INT >= 26 && !context.packageManager.canRequestPackageInstalls()) {
            context.startActivity(Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                Uri.parse("package:" + context.packageName)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
            return false
        }
        val uri = androidx.core.content.FileProvider.getUriForFile(context, context.packageName + ".fileprovider", apk)
        context.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(uri, "application/vnd.android.package-archive")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_ACTIVITY_NEW_TASK))
        return true
    }
}

private sealed interface KrUpdateState {
    data object Checking : KrUpdateState
    data class UpToDate(val version: String) : KrUpdateState
    data class Available(val latest: KrUpdate.Latest) : KrUpdateState
    data class Downloading(val latest: KrUpdate.Latest, val line: String) : KrUpdateState
    data class Failed(val why: String) : KrUpdateState
    data object Personal : KrUpdateState
    data class PersonalNewer(val latest: KrUpdate.Latest) : KrUpdateState
    data class PersonalUpToDate(val version: String) : KrUpdateState
}

@Composable
internal fun KrUpdateCard() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var state by remember { mutableStateOf<KrUpdateState>(
        if (KrUpdate.current == null && KrUpdate.personalBase == null) KrUpdateState.Personal else KrUpdateState.Checking) }

    fun open(url: String) {
        try {
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: Exception) {
            Toast.makeText(context, url, Toast.LENGTH_LONG).show()
        }
    }

    fun check() {
        val base = KrUpdate.personalBase
        val current = KrUpdate.current ?: base ?: return
        state = KrUpdateState.Checking
        scope.launch {
            state = withContext(Dispatchers.IO) {
                try {
                    val latest = KrUpdate.latest()
                    val newer = KrUpdate.newer(latest.version, current)
                    if (base != null) { if (newer) KrUpdateState.PersonalNewer(latest) else KrUpdateState.PersonalUpToDate(base) }
                    else if (newer) KrUpdateState.Available(latest) else KrUpdateState.UpToDate(current)
                } catch (e: Exception) {
                    KrUpdateState.Failed(e.message ?: e.toString())
                }
            }
        }
    }

    fun update(latest: KrUpdate.Latest) {
        val url = latest.apkUrl ?: return open(latest.pageUrl)
        state = KrUpdateState.Downloading(latest, "Downloading…")
        scope.launch {
            val apk = withContext(Dispatchers.IO) {
                runCatching {
                    KrUpdate.download(context, url) { line ->
                        scope.launch(Dispatchers.Main) { state = KrUpdateState.Downloading(latest, line) }
                    }
                }
            }
            state = KrUpdateState.Available(latest)
            apk.fold({ file ->
                if (!KrUpdate.install(context, file))
                    Toast.makeText(context, "Allow installs from this app, then press DOWNLOAD & INSTALL again.", Toast.LENGTH_LONG).show()
            }, { e ->
                Toast.makeText(context, "Update not downloaded: ${e.message}", Toast.LENGTH_LONG).show()
            })
        }
    }

    LaunchedEffect(Unit) { check() }

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(GlowCard)
            .background(LauncherColors.surface)
            .border(BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.5f)), GlowCard)
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("UPDATE", color = LauncherColors.gold, fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 1.sp)
        val (line, button) = when (val s = state) {
            KrUpdateState.Checking -> "Checking GitHub for a new version…" to null
            is KrUpdateState.UpToDate -> "You have the latest version (v${s.version})." to ("CHECK AGAIN" to { check() })
            is KrUpdateState.Available -> "New version v${s.latest.version} is out (you have v${KrUpdate.current}). " +
                "It installs over this one: your settings, saves and English patch stay." to
                ("DOWNLOAD & INSTALL v${s.latest.version}" to { update(s.latest) })
            is KrUpdateState.Downloading -> "v${s.latest.version}: ${s.line}" to null
            is KrUpdateState.Failed -> "Could not reach GitHub (${s.why}). Check the internet." to ("TRY AGAIN" to { check() })
            KrUpdateState.Personal -> "Test build (${BuildConfig.VERSION_NAME}): updates are not checked. Releases:" to
                ("OPEN RELEASES" to { open(KrUpdate.PAGE) })
            is KrUpdateState.PersonalNewer -> "New version v${s.latest.version} is out (you have v${KrUpdate.personalBase}). " +
                "Ask Quina for the update." to ("WHAT'S NEW IN v${s.latest.version}" to { open(s.latest.pageUrl) })
            is KrUpdateState.PersonalUpToDate -> "You have the latest version (v${s.version})." to ("CHECK AGAIN" to { check() })
        }
        Text(line, color = LauncherColors.textPrimary, fontSize = 13.sp, lineHeight = 18.sp)
        button?.let { (label, action) ->
            Text(label, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center,
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(16.dp))
                    .background(Brush.horizontalGradient(listOf(Color(0xFF9B4DFF), Color(0xFF5B21B6))))
                    .clickable { action() }
                    .padding(vertical = 12.dp))
        }
        if (state is KrUpdateState.Available) { // kr-update: the release's page
            Text("Release notes", color = LauncherColors.gold, fontSize = 12.sp,
                modifier = Modifier.clickable { open((state as KrUpdateState.Available).latest.pageUrl) }.padding(vertical = 2.dp))
        }
    }
}
