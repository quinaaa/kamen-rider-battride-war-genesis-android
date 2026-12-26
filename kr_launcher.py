#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Kamen Rider Battride War Genesis (CUSA02716) launcher for Android: Dynasty Warriors 8 XL's launcher (dw8_launcher.py)
built into android-launcher-kr, as wo3u_launcher.py does for Warriors Orochi 3, with
  - app id com.lxnis.kr (next to the other ports), name "Kamen Rider: Battride War Genesis";
  - CUSA02716 accepted as a game folder (versions 01.00 and 01.02);
  - no DW8 eboot entries in the patch catalog: its own 360p-720p choices, drawn with the runtime's scene proxies
    (run-bionic.sh's CUSA02716 block, kr_android_patch.py kr-android-bionic);
  - WIDESCREEN on Home (dmc.ini kr_widescreen): camera aspect of the screen, frame stretched over it;
  - FPS limit 30 / 60 only (60 = the game's frame limiter at 60, KR_60FPS);
  - the SHADOWS row (Patch tab) as OFF / ON: OFF leaves the shadow maps out (run-bionic kr-android-shadows);
  - update 01.02 required (Home card, LAUNCH off without it), as Warriors Orochi 3;
  - the damage check of a picked .pkg or game folder (wo3u_game_check.java/.kt; list kr_files.txt from
    kr_make_manifest.py, made from your own dump);
  - DW8's art for now (dw8_assets_violet: the launcher's own, no game images).
dw8_launcher.py is read and changed in memory; it is not modified on disk.
Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android), GPL-2.0-or-later.
    python3 kr_launcher.py /path/to/dmc_android /path/to/dw8_assets_violet
"""
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
source = (here / 'dw8_launcher.py').read_text(encoding='utf-8')
CHANGES = [
    ("APP_ID = 'com.lxnis.dw8xl'", "APP_ID = 'com.lxnis.kr'"),
    ("APP_NAME = 'Dynasty Warriors 8: Xtreme Legends'", "APP_NAME = 'Kamen Rider: Battride War Genesis'"),
    ("SHORT = 'Dynasty Warriors 8 XL'", "SHORT = 'Kamen Rider Battride War Genesis'"),
    ("FILE_TAG = 'DW8'", "FILE_TAG = 'KR'"),
    ("SERIAL = 'CUSA00365'", "SERIAL = 'CUSA02716'"),
    ("\n\n# dw8-android-shadows3 (2026-12-17)",
     "\nPATCH_XML = KR_PATCH_XML(PATCH_XML_EMPTY)  # kr-android-reso: no DW8 eboot entries\n\n# dw8-android-shadows3 (2026-12-17)"),
    ("'<string name=\"title_god_of_war_iii\">DYNASTY WARRIORS 8</string>'",
     "'<string name=\"title_god_of_war_iii\">KAMEN RIDER</string>'"),
    ("('猛将传 完全版' if zh else 'XTREME LEGENDS')", "('BATTRIDE WAR GENESIS' if zh else 'BATTRIDE WAR GENESIS')"),
    ("'<string name=\"user_zone_default_name\">Zhao Yun</string>'", "'<string name=\"user_zone_default_name\">Rider</string>'"),
    ("'tag': 'Dynasty Warriors 8 XL launcher',", "'tag': 'Kamen Rider Battride War Genesis launcher',"),
    ("'name': 'Dynasty Warriors 8: Xtreme Legends Complete Edition',", "'name': 'Kamen Rider Battride War Genesis',"),
    ("'app_ver': '01.00',", "'app_ver': '01.02',"),
    ("'DW8XL PC Port by worrycloud23 (GPL-2.0): NGS2, ATRAC9, ulthreads, AvPlayer and GPU fixes for this game',",
     "'DW8XL PC Port by worrycloud23 (GPL-2.0): NGS2, ATRAC9, ulthreads, AvPlayer and GPU fixes this port builds on',"),
    ("repo / 'android-launcher-dw8'", "repo / 'android-launcher-kr'"),
    ("'1.0-dw8-'", "'1.0-kr-'"),
    ("SHADOW_NOOP = _DW8_NOOP_LINE", "SHADOW_NOOP = KR_NOOP"),
    ("SHADOW_APPVER = '01.00'", "SHADOW_APPVER = '01.02'"),
    ('f\'            "{SERIAL}" to setOf("01.00", "01.03"), // dw8-android: Dynasty Warriors 8 XL\\n\'',
     'f\'            "{SERIAL}" to setOf("01.00", "01.02"), // kr-android: Kamen Rider Battride War Genesis\\n\''),
    ("    edit(java / 'game/GameActivity.java', dw8_needs_update) # wo3u-android-needs102: exit 43 explained\n",
     "    # kr-android: no version message (Warriors Orochi 3's)\n"),
]
for old, new in CHANGES:
    if source.count(old) != 1:
        sys.exit(f'STOP: dw8_launcher.py: {old[:60]!r} found {source.count(old)}x (expected 1)')
    source = source.replace(old, new)
# kr-android-shadows (2026-12-24): SHADOWS as OFF / ON (Home and Patch tab rows); smaller maps are not found yet.
_LEVELS_OLD = '    val levels = listOf("off" to "OFF", "low" to "LOW", "medium" to "MED", "high" to "HIGH")'
if source.count(_LEVELS_OLD) != 2:
    sys.exit(f'STOP: dw8_launcher.py: shadow levels found {source.count(_LEVELS_OLD)}x (expected 2)')
source = source.replace(_LEVELS_OLD, '    val levels = listOf("off" to "OFF", "high" to "ON") // kr-android-shadows')

# kr-android-reso (2026-12-23): 360p-720p as on the PC (kr_android_run.sh KR_RES): the runtime draws the 3D scene into
# smaller proxies (run-bionic: GOW3_SCENE_RES, GOW3_SCENE_LAYOUT=wo3u) and the game keeps its 1920x1080 frame. The
# entries only name the choice for the RESOLUTION row: one line writing the byte already there (the first byte of
# the frame limiter's code, eboot 01.02 0x24a8c8; kr_60fps.xml's pattern).
KR_NOOP = ('            <Line Type="bytes" Address="0x24a8c8" Value="c4" '
           'Pattern="c4 c1 7a 10 86 d0 02 00 00 41 83 be f8 02 00 00 00 c5 f2 5e c8 75 0d c4 c1 7a 5e 86 d4 02 00 00" At="0x0" />')
KR_SIZES = (('360p', '640x360'), ('480p', '854x480'), ('540p', '960x540'), ('720p', '1280x720'))


def KR_PATCH_XML(empty):
    blocks = ''.join(
        f'    <Metadata Title="Kamen Rider Battride War Genesis" Name="Resolution Patch - {name}" '
        f'Note="Draws the 3D scene at {size} (scene proxies in the runtime) and scales it to the screen; the game keeps '
        f'its 1920x1080 frame. This entry changes nothing in the game." '
        f'Author="kr-android-reso" PatchVer="1.0" AppVer="01.02" AppElf="eboot.bin" isEnabled="false">\n'
        f'        <PatchList>\n{KR_NOOP}\n        </PatchList>\n    </Metadata>\n'
        for name, size in KR_SIZES)
    return empty.replace('</Patch>\n', blocks + '</Patch>\n', 1)


sys.path.insert(0, str(here))
exec(compile(source, str(here / 'dw8_launcher.py') + ' (kr)', 'exec'),
     {'__name__': '__main__', '__file__': str(here / 'dw8_launcher.py'), 'KR_PATCH_XML': KR_PATCH_XML, 'KR_NOOP': KR_NOOP})

# kr-android-fps (2026-12-23): the FPS limit row offers 30 and 60 only (no "Unlimited"): 60 is the frame limiter at 60
# (run-bionic KR_60FPS), anything else the game's own 30.
_lp = Path(sys.argv[1]) / 'android-launcher-kr/app/src/main/java/com/gow3/android/data/model/LaunchParams.kt'
_old = 'option.value == "0" || (option.value.toIntOrNull() ?: 0) <= cap'
_new = 'option.value != "0" && (option.value.toIntOrNull() ?: 0) <= cap /* kr-android-fps: no Unlimited */'
_text = _lp.read_text(encoding='utf-8')
if 'kr-android-fps' not in _text:
    if _text.count(_old) != 1:
        sys.exit(f'STOP: LaunchParams.kt: the FPS limit filter found {_text.count(_old)}x (kr-android-fps)')
    _lp.write_text(_text.replace(_old, _new), encoding='utf-8')
    print('LaunchParams.kt: FPS limit 30 / 60 (no Unlimited)')
print('Kamen Rider launcher: android-launcher-kr (com.lxnis.kr, CUSA02716 01.02)')

# kr-gamecheck (2026-12-24): the picked .pkg or game folder is checked for damage before it is used, as in Warriors
# Orochi 3 (wo3u_game_check.java / wo3u_game_check_ui.kt). The known good list is kr_files.txt (kr_make_manifest.py,
# sizes and SHA-256 of your own dump; no game data in it). Without it a folder is only read, not compared.
import re as _re
import shutil as _sh
_app = Path(sys.argv[1]) / 'android-launcher-kr/app/src/main'
_java = _app / 'java/com/gow3/android'


def _edit(path, fn):
    text = path.read_text(encoding='utf-8')
    new = fn(text)
    if new != text:
        path.write_text(new, encoding='utf-8')


def _once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f'STOP: {what}: found {text.count(old)}x (kr-gamecheck)')
    return text.replace(old, new)


_list, _list_dst = here / 'kr_files.txt', _app / 'assets/kr_files.txt'
_ver = '01.02'
if _list.is_file():
    _m = _re.search(r'CUSA02716 (01\.0[02])', _list.open(encoding='utf-8').readline())
    if not _m:
        sys.exit('STOP: kr_files.txt: first line is not a kr-gamecheck list (python3 kr_make_manifest.py)')
    _ver = _m.group(1)
    _list_dst.parent.mkdir(parents=True, exist_ok=True)
    _sh.copyfile(_list, _list_dst)
    print(f'Launcher: the folder check knows {sum(1 for l in _list.open(encoding="utf-8") if l[:1] != "#")} game files '
          f'(kr_files.txt, {_ver})')
else:
    if _list_dst.exists():
        _list_dst.unlink()
    print('Launcher: no kr_files.txt (python3 kr_make_manifest.py): a game folder is only read, not compared')
for _src in ('wo3u_game_check.java', 'wo3u_game_check_ui.kt'):
    if not (here / _src).is_file():
        sys.exit(f'STOP: missing {here / _src}')
_j = (here / 'wo3u_game_check.java').read_text(encoding='utf-8')
if _ver != '01.02':
    _j = _once(_j, 'when update 01.02 is added', f'when the game is version {_ver}', 'GameCheck.java summary')
(_java / 'data/session/GameCheck.java').write_text(_j.replace('// wo3u-gamecheck', '// wo3u-gamecheck (kr-gamecheck)'), encoding='utf-8')
_k = (here / 'wo3u_game_check_ui.kt').read_text(encoding='utf-8')
_k = _once(_k, 'private const val LIST = "wo3u_files.txt"', 'private const val LIST = "kr_files.txt"', 'GameCheckUi list')
_k = _once(_k, '"WO3U-game-check"', '"KR-game-check"', 'GameCheckUi thread')
(_java / 'data/session/GameCheckUi.kt').write_text(_k, encoding='utf-8')

_p = _java / 'data/session/PkgImport_bsr.kt'
_t = _p.read_text(encoding='utf-8')
if 'kr-gamecheck' not in _t:
    _t = _once(_t, '        prepare(kind, file)\n        return true\n', '        check(kind, file) // kr-gamecheck\n        return true\n', 'PkgImport picked')
    _t = _once(_t, '    /** Checks the picked package, then writes the index and the small game folder. */\n',
               '    private var checked = "" // kr-gamecheck: the check\'s line for the last message\n\n'
               '    /** kr-gamecheck: is it the right package, and is it damaged? Then [prepare]. */\n'
               '    private fun check(kind: Kind, picked: File) {\n'
               '        running = true\n'
               '        GameCheckUi.run(activity, picked.name,\n'
               '            work = { stop, progress ->\n'
               '                PkgFileSystem.open(picked).use { fs ->\n'
               '                    problemOf(kind, fs.info())?.let { throw PkgException(PkgException.Kind.UNSUPPORTED, it) }\n'
               '                }\n'
               '                GameCheck.pkg(picked, stop, progress)\n'
               '            },\n'
               '            use = { line -> checked = line; prepare(kind, picked) },\n'
               '            again = { running = false; openPicker(kind) },\n'
               '            failed = { e -> running = false; message("This .pkg can\'t be used", reason(e)) },\n'
               '        )\n'
               '    }\n\n'
               '    /** Checks the picked package, then writes the index and the small game folder. */\n', 'PkgImport check')
    _t = _once(_t, '                result = String.format(\n', '                result = checked + "\\n\\n" + String.format(\n', 'PkgImport result')
    _p.write_text(_t, encoding='utf-8')

_g = _java / 'data/session/GameFolderManager.kt'
_t = _g.read_text(encoding='utf-8')
if 'kr-gamecheck' not in _t:
    _t = _once(_t, '        if (kind == Kind.GAME) gamePrefs.setGameDir(path) else gamePrefs.setUpdateDir(path)\n',
               f'        // kr-gamecheck: looked at for damage first; the whole {_ver} game against the known good list\n'
               '        val game = if (kind == Kind.GAME) File(path) else File(gamePrefs.gameDir() ?: path)\n'
               '        val update = if (kind == Kind.UPDATE) File(path) else null\n'
               f'        val complete = com.gow3.android.data.model.GameSfo.read(File(update ?: game, "sce_sys/param.sfo"))?.get("APP_VER") == "{_ver}"\n'
               '        val list = GameCheckUi.list(activity)\n'
               '        GameCheckUi.run(activity, path,\n'
               '            work = { stop, progress -> GameCheck.folder(game, update, list, complete, stop, progress) },\n'
               '            use = { line ->\n'
               '                if (kind == Kind.GAME) { if (complete) gamePrefs.clearUpdateDir(); gamePrefs.setGameDir(path) } else gamePrefs.setUpdateDir(path)\n'
               '                android.widget.Toast.makeText(activity, line, android.widget.Toast.LENGTH_LONG).show()\n'
               '            },\n'
               '            again = { showFolderDialog(kind) },\n'
               '            failed = { e ->\n'
               '                AlertDialog.Builder(activity).setMessage(e.message ?: e.toString())\n'
               '                    .setPositiveButton(activity.getString(R.string.dialog_ok), null).show()\n'
               '            },\n'
               '        )\n', 'GameFolderManager chosen')
    _g.write_text(_t, encoding='utf-8')
print('Launcher: damage check of the picked .pkg / game folder (kr-gamecheck)')

# kr-android-wide (2026-12-24): WIDESCREEN on Home (dmc.ini kr_widescreen, as Warriors Orochi 3). The app gives
# run-bionic the screen size (KR_SCREEN_W/H; not GOW3_SCREEN_W/H, which run-bionic sets from the display mode) and
# stretches the frame over the screen (display_stretch 0 -> 1) while it is on.
_ga = _java / 'game/GameActivity.java'
_t = _ga.read_text(encoding='utf-8')
if 'kr-android-wide' not in _t:
    _t = _once(_t, 'env.put("FXD_FILES",FILES); env.put("GOW3_ANDROID_INPUT","1");\n',
               'env.put("FXD_FILES",FILES); env.put("GOW3_ANDROID_INPUT","1");\n'
               '            { android.util.DisplayMetrics krDm=new android.util.DisplayMetrics(); // kr-android-wide\n'
               '              getWindowManager().getDefaultDisplay().getRealMetrics(krDm);\n'
               '              env.put("KR_SCREEN_W",String.valueOf(krDm.widthPixels));\n'
               '              env.put("KR_SCREEN_H",String.valueOf(krDm.heightPixels)); }\n', 'GameActivity screen size')
    _t = _once(_t, '    private int displayMode() {\n',
               '    private int displayMode() { // kr-android-wide\n'
               '        int m = displayModeIni();\n'
               '        return m == 0 && krWide() ? 1 : m;\n'
               '    }\n'
               '    /** kr-android-wide: the Home WIDESCREEN switch (dmc.ini kr_widescreen), on a screen wider than 16:9 only. */\n'
               '    private boolean krWide() {\n'
               '        String v = Gow3Settings.read(configIni(), "kr_widescreen");\n'
               '        if (v == null || !v.trim().equals("1")) return false;\n'
               '        android.util.DisplayMetrics dm = new android.util.DisplayMetrics();\n'
               '        getWindowManager().getDefaultDisplay().getRealMetrics(dm);\n'
               '        int w = Math.max(dm.widthPixels, dm.heightPixels), h = Math.min(dm.widthPixels, dm.heightPixels);\n'
               '        return h > 0 && w * 9L > h * 16L * 101 / 100;\n'
               '    }\n'
               '    private int displayModeIni() {\n', 'GameActivity displayMode')
    _ga.write_text(_t, encoding='utf-8')
_hs = _java / 'feature/home/HomeScreen.kt'
_t = _hs.read_text(encoding='utf-8')
if 'kr_widescreen' not in _t:  # the WIDESCREEN switch on Home (Basara's), as Warriors Orochi 3 (wo3u-widecam)
    _t = _once(_t, 'private const val BSR_WIDESCREEN = false', 'private const val BSR_WIDESCREEN = true // kr-android-wide', 'HomeScreen widescreen switch')
    if _t.count('iniValues["bsr_widescreen"]') != 2 or _t.count('mapOf("bsr_widescreen" to') != 2:
        sys.exit('STOP: HomeScreen.kt: the widescreen switch is not where it was (kr-android-wide)')
    _t = _t.replace('iniValues["bsr_widescreen"]', 'iniValues["kr_widescreen"]').replace('mapOf("bsr_widescreen" to', 'mapOf("kr_widescreen" to')
    _hs.write_text(_t, encoding='utf-8')
print('Launcher: WIDESCREEN on Home; screen size to run-bionic (kr-android-wide)')

# kr-needupdate (2026-12-24): the port needs 01.02 (60 FPS, widescreen, the resolution entries and the recompiled
# module are made for its eboot), as Warriors Orochi 3 (wo3u-needupdate): Home says so under the game card with a
# button to add the update, LAUNCH stays off until it is in, and the first-run page marks the update as required.
_UPDATE_CARD = """
/** kr-needupdate: under the game card while the 1.02 update is missing: what is needed and the button to add it. */
@Composable
private fun UpdateNeededCard(gameDir: String?) {
    val activity = LocalContext.current as? android.app.Activity ?: return
    val fromPkg = gameDir != null && File(gameDir, ".bsr-pkg").isFile
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(GlowCard)
            .background(LauncherColors.surface)
            .border(BorderStroke(1.dp, LauncherColors.gold), GlowCard)
            .padding(14.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("UPDATE 01.02 REQUIRED", color = LauncherColors.gold, fontFamily = Bebas, fontSize = 20.sp, letterSpacing = 1.sp)
        Text(
            if (fromPkg) "The game is loaded without its update. Add the update's .pkg (v01.02) to start."
            else "The game is loaded without its update. Choose the update folder (v01.02) to start.",
            color = LauncherColors.textMuted, fontSize = 12.sp, lineHeight = 16.sp, textAlign = TextAlign.Center,
        )
        Text(
            if (fromPkg) "ADD UPDATE PKG" else "CHOOSE UPDATE FOLDER",
            color = LauncherColors.textPrimary, fontSize = 13.sp, fontWeight = FontWeight.Bold, letterSpacing = 0.5.sp,
            textAlign = TextAlign.Center,
            modifier = Modifier
                .fillMaxWidth()
                .glowPill(GlowViolet, 12.dp)
                .clickable { // the result comes back through MainActivity
                    if (fromPkg) com.gow3.android.data.session.PkgImport(activity).chooseUpdatePkg()
                    else com.gow3.android.data.session.GameFolderManager(activity).chooseUpdateFolder()
                }
                .padding(vertical = 13.dp),
        )
    }
}
"""


def _home_update(t):
    if 'kr-needupdate' in t:
        return t
    t = _once(t, '    fun launch() {\n        when (val state = identity) {\n            is GameIdentityState.Ready -> onStartGame()\n',
              '    // kr-needupdate: the port is made for 1.02; without it LAUNCH stays off\n'
              '    val updateNeeded = when (val state = identity) {\n'
              '        is GameIdentityState.Ready -> state.catalog.appVersion != "01.02"\n'
              '        is GameIdentityState.Failed -> state.problem == CatalogProblem.VERSION || state.problem == CatalogProblem.INVALID_UPDATE\n'
              '        GameIdentityState.Loading -> false\n'
              '    }\n\n'
              '    fun launch() {\n        if (updateNeeded) return\n        when (val state = identity) {\n            is GameIdentityState.Ready -> onStartGame()\n', 'HomeScreen launch')
    for old, new, what in (('GameIdentityCard(identity, onOpenStorageCategory)\n', None, 'game card'),
                           ('LaunchButton(::launch)\n', 'LaunchButton(updateNeeded, ::launch)\n', 'LAUNCH')):
        if t.count(old) != 2:
            sys.exit(f'STOP: HomeScreen {what}: found {t.count(old)}x (expected 2, kr-needupdate)')
        if new:
            t = t.replace(old, new)
    lines = []
    for line in t.split('\n'):
        lines.append(line)
        if line.strip() == 'GameIdentityCard(identity, onOpenStorageCategory)':
            lines.append(line[:len(line) - len(line.lstrip())] + 'if (updateNeeded) UpdateNeededCard(gameDir) // kr-needupdate')
    t = '\n'.join(lines)
    t = _once(t, 'private fun LaunchButton(onClick: () -> Unit) {\n', 'private fun LaunchButton(off: Boolean, onClick: () -> Unit) {\n', 'LaunchButton')
    a = t.index('private fun LaunchButton(off')
    b = t.index('\n}\n', a)
    fn = _once(t[a:b], '            .glowPill(GlowLaunch, 18.dp) // dw8-android-glow\n            .clickable(onClick = onClick)\n',
               '            .then(if (off) Modifier.clip(GlowPill).background(LauncherColors.navSurface)\n'
               '                .border(BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.25f)), GlowPill)\n'
               '                else Modifier.glowPill(GlowLaunch, 18.dp)) // dw8-android-glow\n'
               '            .clickable(enabled = !off, onClick = onClick)\n', 'LaunchButton look')
    fn = _once(fn, 'stringResource(R.string.launch_button), color = LauncherColors.textPrimary',
               'stringResource(R.string.launch_button), color = if (off) LauncherColors.textMuted else LauncherColors.textPrimary', 'LaunchButton text')
    fn = _once(fn, 'Text(stringResource(R.string.start_game_button), color', 'Text(if (off) "UPDATE 01.02 REQUIRED" else stringResource(R.string.start_game_button), color', 'LaunchButton line')
    t = t[:a] + fn + t[b:]
    return t.rstrip('\n') + '\n' + _UPDATE_CARD


def _first_update(t):
    if 'kr-needupdate' in t:
        return t
    t = _once(t, '    val ready = identity is GameIdentityState.Ready\n',
              '    val ready = identity is GameIdentityState.Ready\n'
              '    val whole = (identity as? GameIdentityState.Ready)?.catalog?.appVersion == "01.02" // kr-needupdate\n', 'FirstRunScreen version')
    t = _once(t, '                tag = stringResource(R.string.first_run_optional),\n                tagHighlighted = false,\n',
              '                tag = if (whole) "OK" else stringResource(R.string.first_run_required),\n                tagHighlighted = !whole,\n', 'FirstRunScreen tag')
    return _once(t, '"Optional: the update\'s .pkg, read together with the game\'s .pkg."',
                 '"Update 01.02 is required: its .pkg, read together with the game\'s .pkg."', 'FirstRunScreen text')



_edit(_java / 'feature/home/HomeScreen.kt', _home_update)
_edit(_java / 'feature/firstrun/FirstRunScreen.kt', _first_update)
print('Launcher: LAUNCH needs update 01.02 (kr-needupdate)')

# kr-driverbox (2026-12-24): the GPU DRIVER card on Settings > Driver without the darker box inside it (the card
# already has its own background and border).
_dm = _java / 'feature/settings/DriverManagerCard.kt'
_t = _dm.read_text(encoding='utf-8')
if 'kr-driverbox' not in _t:
    _t = _once(_t, '    Column(\n        modifier = Modifier\n            .fillMaxWidth()\n            .background(LauncherColors.navSurface),\n',
               '    Column(\n        modifier = Modifier\n            .fillMaxWidth(), // kr-driverbox: no inner box\n', 'DriverManagerCard box')
    _dm.write_text(_t, encoding='utf-8')
print('Launcher: GPU DRIVER card without the inner box (kr-driverbox)')

# kr-driverlist (2026-12-24): the Download drivers window: a driver group and each file row had the pill shape (50 %
# corners), so a tall group became an oval and clipped its rows. Rounded corners instead (16 dp group, 12 dp row).
_dd = _java / 'feature/settings/DriverDownloadDialog.kt'
_t = _dd.read_text(encoding='utf-8')
if 'kr-driverlist' not in _t:
    _t = _once(_t, '            .clip(GlowPill)\n            .background(LauncherColors.navSurface)\n'
                   '            .border(BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.3f)), GlowPill)\n',
               '            .clip(RoundedCornerShape(16.dp)) // kr-driverlist\n            .background(LauncherColors.navSurface)\n'
               '            .border(BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.3f)), RoundedCornerShape(16.dp))\n',
               'DriverDownloadDialog group')
    _t = _once(_t, '            .clip(GlowPill)\n            .background(LauncherColors.surface)\n            .padding(horizontal = 10.dp, vertical = 8.dp),\n',
               '            .clip(RoundedCornerShape(12.dp)) // kr-driverlist\n            .background(LauncherColors.surface)\n'
               '            .padding(horizontal = 10.dp, vertical = 8.dp),\n', 'DriverDownloadDialog row')
    _dd.write_text(_t, encoding='utf-8')
print('Launcher: Download drivers window with rounded corners, not ovals (kr-driverlist)')

# kr-solbox (2026-12-24): About > DONATE: the SOL Address box had the pill shape, so its tall box became an oval that
# cut the first letter and the COPY button. Rounded corners (16 dp) instead.
_ab = _java / 'feature/about/AboutScreen.kt'
_t = _ab.read_text(encoding='utf-8')
if 'kr-solbox' not in _t:
    _t = _once(_t, '                .clip(GlowPill)\n                .background(LauncherColors.navSurface)\n                .padding(horizontal = 14.dp, vertical = 12.dp),\n',
               '                .clip(androidx.compose.foundation.shape.RoundedCornerShape(16.dp)) // kr-solbox\n'
               '                .background(LauncherColors.navSurface)\n                .padding(horizontal = 14.dp, vertical = 12.dp),\n',
               'AboutScreen SOL box')
    _ab.write_text(_t, encoding='utf-8')
print('Launcher: SOL Address box with rounded corners (kr-solbox)')

# kr-driversheet (2026-12-24): the GPU DRIVER picker on Home as a window in the middle of the screen (as Download
# drivers), not a sheet from the bottom, and a violet MANAGE DRIVERS button (was the gold line MANAGE DRIVERS · DOWNLOAD / DELETE).
_lp2 = _java / 'feature/home/LaunchParameters.kt'
_t = _lp2.read_text(encoding='utf-8')
if 'kr-driversheet' not in _t:
    # the whole panel in the middle of the screen (a window, as Download drivers), not a sheet from the bottom
    _t = _once(_t, '        ModalBottomSheet(\n            onDismissRequest = { sheetOpen = false },\n            containerColor = LauncherColors.surface,\n        ) {\n',
               '        androidx.compose.ui.window.Dialog(onDismissRequest = { sheetOpen = false }) { // kr-driversheet: centred\n'
               '            Box(\n'
               '                Modifier\n'
               '                    .fillMaxWidth()\n'
               '                    .clip(com.gow3.android.ui.components.GlowCard)\n'
               '                    .background(LauncherColors.surface)\n'
               '                    .border(BorderStroke(1.dp, LauncherColors.gold.copy(alpha = 0.5f)), com.gow3.android.ui.components.GlowCard)\n'
               '                    .padding(vertical = 20.dp),\n'
               '            ) {\n', 'driver sheet window')
    _t = _once(_t, '                    .fillMaxWidth()\n                    .padding(horizontal = 20.dp),\n                verticalArrangement = Arrangement.spacedBy(2.dp),\n',
               '                    .fillMaxWidth()\n                    .verticalScroll(androidx.compose.foundation.rememberScrollState())\n'
               '                    .padding(horizontal = 20.dp),\n                verticalArrangement = Arrangement.spacedBy(2.dp),\n', 'driver sheet scroll')
    a = _t.index('                Row(\n                    modifier = Modifier\n                        .fillMaxWidth()\n                        .clickable {\n                            sheetOpen = false\n                            onManageDrivers()')
    b = _t.index('                Spacer(Modifier.height(24.dp))\n', a)
    _t = _t[:a] + (
        '                Spacer(Modifier.height(12.dp))\n'
        '                Text( // kr-driversheet: a violet button\n'
        '                    "MANAGE DRIVERS",\n'
        '                    color = LauncherColors.textPrimary, fontSize = 13.sp,\n'
        '                    fontWeight = FontWeight.Bold, letterSpacing = 0.5.sp,\n'
        '                    textAlign = androidx.compose.ui.text.style.TextAlign.Center,\n'
        '                    modifier = Modifier\n'
        '                        .fillMaxWidth()\n'
        '                        .glowPill(com.gow3.android.ui.components.GlowViolet, 12.dp)\n'
        '                        .clickable {\n'
        '                            sheetOpen = false\n'
        '                            onManageDrivers()\n'
        '                        }\n'
        '                        .padding(vertical = 13.dp),\n'
        '                )\n'
        '            }\n') + _t[b:].replace('                Spacer(Modifier.height(24.dp))\n', '', 1)
    _t = _once(_t, 'import com.gow3.android.ui.components.GlowPill // dw8-android-pill\n',
               'import com.gow3.android.ui.components.GlowPill // dw8-android-pill\n'
               'import com.gow3.android.ui.components.glowPill // kr-driversheet\n'
               'import androidx.compose.foundation.verticalScroll // kr-driversheet\n', 'LaunchParameters import')
    _lp2.write_text(_t, encoding='utf-8')
print('Launcher: GPU DRIVER picker as a centred window, violet MANAGE DRIVERS button (kr-driversheet)')

# kr-modscard (2026-12-24): the MOD & PATCH page: the game card (CUSA02716 · 01.02, patches, note) and the patch cards
# had the pill shape, so the tall card became an oval that cut its text. Rounded corners (24 dp) instead.
_ms = _java / 'feature/mods/ModsScreen.kt'
_t = _ms.read_text(encoding='utf-8')
if 'kr-modscard' not in _t:
    _t = _once(_t, 'Surface(color = LauncherColors.navSurface, shape = GlowPill,',
               'Surface(color = LauncherColors.navSurface, shape = RoundedCornerShape(24.dp) /* kr-modscard */,', 'ModsScreen game card')
    _t = _once(_t, 'Surface(color = LauncherColors.surface, shape = GlowPill,',
               'Surface(color = LauncherColors.surface, shape = RoundedCornerShape(24.dp) /* kr-modscard */,', 'ModsScreen patch card')
    _ms.write_text(_t, encoding='utf-8')
print('Launcher: MOD & PATCH cards with rounded corners (kr-modscard)')

# kr-driverauto (2026-12-24): a driver that was just downloaded (Download drivers) or imported (IMPORT DRIVERS) is
# selected at once (dmc.ini gpu_driver), so the next game start uses it; the system driver stays one tap away.
_dd = _java / 'feature/settings/DriverDownloadDialog.kt'
_t = _dd.read_text(encoding='utf-8')
if 'kr-driverauto' not in _t:
    _t = _once(_t, '                            DownloadedMarks.mark(context, asset.downloadUrl)\n',
               '                            com.gow3.android.data.driver.DriverManager.select( // kr-driverauto: the new driver is used\n'
               '                                com.gow3.android.data.Gow3Data.config(context), install.id)\n'
               '                            DownloadedMarks.mark(context, asset.downloadUrl)\n', 'DriverDownloadDialog select')
    _dd.write_text(_t, encoding='utf-8')
_dm = _java / 'feature/settings/DriverManagerCard.kt'
_t = _dm.read_text(encoding='utf-8')
if 'kr-driverauto' not in _t:
    _t = _once(_t, '                    is DriverInstallResult.Success ->\n                        Toast.makeText(\n',
               '                    is DriverInstallResult.Success -> {\n'
               '                        DriverManager.select(Gow3Data.config(context), install.id) // kr-driverauto\n'
               '                        Toast.makeText(\n', 'DriverManagerCard import select')
    _t = _once(_t, '                            doneFmt.format(install.name),\n                            Toast.LENGTH_SHORT,\n                        ).show()\n',
               '                            doneFmt.format(install.name),\n                            Toast.LENGTH_SHORT,\n                        ).show()\n'
               '                    }\n', 'DriverManagerCard import block')
    _dm.write_text(_t, encoding='utf-8')
print('Launcher: a downloaded or imported driver is selected at once (kr-driverauto)')

# kr-mods (2026-12-24): a mods folder over the game, as shadPS4 reads <game>-mods (the fan English patch's
# apply_kit.py output, CUSA02716-mods: only the changed files, no game data from us). Looked for at
# <game folder>-mods, then <internal storage>/PS4/CUSA02716-mods (next to the .pkg files), or dmc.ini kr_mods_dir.
# Found: the boot image and the patch compile use its eboot.bin (translated strings, same code), through a small
# folder of links to the game in the app's storage, and launch.env names it for the runtime (GOW3_APP0_OVERLAY,
# kr_android_patch.py kr-android-overlay).
_gp = _java / 'data/Gow3Prepare.kt'
_t = _gp.read_text(encoding='utf-8')
if 'kr-mods' not in _t:
    _t = _once(_t, '        val eboot = File(gameDir, "eboot.bin")\n',
               '        // kr-mods: a mods folder over the game (its eboot.bin is the one prepared)\n'
               '        val krMods = krModsDir(gameDir, catalog.titleId, ini)\n'
               '        val prepDir = if (krMods != null && File(krMods, "eboot.bin").isFile) krView(context, gameDir, krMods) ?: gameDir else gameDir\n'
               '        if (krMods != null) Log.i(TAG, "mods folder ${krMods.path} (prepared from ${prepDir.path})")\n'
               '        val eboot = File(prepDir, "eboot.bin")\n', 'Gow3Prepare eboot')
    _t = _once(_t, '            nativeBootLinked(gameDir.absolutePath, outDir.absolutePath, modules.toTypedArray())\n',
               '            nativeBootLinked(prepDir.absolutePath, outDir.absolutePath, modules.toTypedArray()) // kr-mods\n',
               'Gow3Prepare boot image')
    _t = _once(_t, '            appendLine("export GOW3_PATCH_INPUTS=\'{}\'")\n',
               '            appendLine("export GOW3_PATCH_INPUTS=\'{}\'")\n'
               '            if (krMods != null) appendLine("export GOW3_APP0_OVERLAY=\'${krMods.absolutePath}\'") // kr-mods\n',
               'Gow3Prepare launch.env')
    _t = _once(_t, '    private fun sha256(file: File): String {\n',
               '    /** kr-mods: the mods folder for this game, or null. */\n'
               '    private fun krModsDir(gameDir: File, titleId: String, ini: Map<String, String>): File? {\n'
               '        val named = ini["kr_mods_dir"]?.trim()?.takeIf { it.isNotEmpty() && it != "0" }\n'
               '        if (ini["kr_mods_dir"]?.trim() == "0") return null\n'
               '        val candidates = listOfNotNull(\n'
               '            named?.let { File(it) },\n'
               '            File(gameDir.path.trimEnd(\'/\') + "-mods"),\n'
               '            File(android.os.Environment.getExternalStorageDirectory(), "PS4/$titleId-mods"),\n'
               '        )\n'
               '        return candidates.firstOrNull { it.isDirectory && (it.list()?.isNotEmpty() == true) }\n'
               '    }\n'
               '    /** kr-mods: links to the game\'s files with the mods\' eboot.bin, for the boot image (app storage). */\n'
               '    private fun krView(context: Context, gameDir: File, mods: File): File? = try {\n'
               '        val view = File(context.filesDir, "kr_mods_view")\n'
               '        view.deleteRecursively(); view.mkdirs()\n'
               '        File(mods, "eboot.bin").copyTo(File(view, "eboot.bin"), overwrite = true)\n'
               '        gameDir.listFiles()?.forEach { child ->\n'
               '            if (child.name != "eboot.bin") android.system.Os.symlink(child.absolutePath, File(view, child.name).path)\n'
               '        }\n'
               '        view\n'
               '    } catch (error: Exception) {\n'
               '        Log.e(TAG, "mods view failed", error); null\n'
               '    }\n'
               '    private fun sha256(file: File): String {\n', 'Gow3Prepare helpers')
    _gp.write_text(_t, encoding='utf-8')
print('Launcher: mods folder over the game (English patch), eboot from it (kr-mods)')

# kr-malisx (2026-12-24): malisx2 (bmdhacks, a Vulkan driver for Arm Mali on the stock kbase kernel driver) in the
# driver download list, after the two PanVK builds. On the Pixel 7 Pro (Mali-G710) it runs the game where the system
# driver does not. run-bionic already copies its frames by the CPU (bsr-android-malisxcopy).
import json as _json
_ds = _app / 'assets/driver_sources.json'
if _ds.is_file():
    _src = _json.loads(_ds.read_text(encoding='utf-8'))
    if not any(s.get('id') == 'malisx2' for s in _src['sources']):
        _at = next((i + 1 for i, s in enumerate(_src['sources']) if s.get('gpuVendor') == 'arm'), 0)
        for i, s in enumerate(_src['sources']):
            if s.get('gpuVendor') == 'arm':
                _at = i + 1
        _src['sources'].insert(_at, {
            'id': 'malisx2',
            'name': 'malisx2 (Mali)',
            'description': 'bmdhacks\' Vulkan driver for Arm Mali on the stock kbase kernel driver: G31/G51/G52/G76, '
                           'G57/G68/G77/G78, G310/G510/G610/G710 (Pixel 7), G615/G715, G620/G720. Pick the malisx2-*.zip '
                           '(not the aarch64 .tar.gz).',
            'apiUrl': 'https://api.github.com/repos/bmdhacks/malisx2/releases',
            'repoUrl': 'https://github.com/bmdhacks/malisx2',
            'gpuVendor': 'arm',
        })
        _ds.write_text(_json.dumps(_src, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print('Launcher: malisx2 (Mali) in the driver downloads (kr-malisx)')
else:
    print('Launcher: no driver_sources.json: malisx2 not added (kr-malisx)')

# kr-fpsdefault (2026-12-24): the Home FPS row showed 60 while dmc.ini had no fps_limit yet, and the runtime reads a
# missing key as 30 (run-bionic kr-android-bionic): a tester saw "60" but played at 30. The row now shows 30 when the
# key is missing (what the game gets) and offers only what the runtime has: 30 and 60.
_lp = _java / 'data/model/LaunchParams.kt'
_t = _lp.read_text(encoding='utf-8')
if 'kr-fpsdefault' not in _t:
    _old = ('                LaunchOption("30", R.string.param_option_30),\n'
            '                LaunchOption("60", R.string.param_option_60),\n'
            '                LaunchOption("120", R.string.param_option_120),\n'
            '                LaunchOption("240", R.string.param_option_240),\n'
            '                LaunchOption("0", R.string.param_option_unlimited),\n'
            '            ),\n'
            '            // 移动端优化默认值：以 60 封顶，避免无限帧率导致发热与耗电。\n'
            '            // 与 tools/android/config/gow3-default.ini 保持一致。\n'
            '            defaultValue = "60",\n')
    _new = ('                LaunchOption("30", R.string.param_option_30),\n'
            '                LaunchOption("60", R.string.param_option_60),\n'
            '            ),\n'
            '            defaultValue = "30", // kr-fpsdefault: a missing fps_limit is 30 in the runtime; only 30 and 60 exist\n')
    if _t.count(_old) != 1:
        sys.exit(f'STOP: LaunchParams.kt fps_limit found {_t.count(_old)}x (kr-fpsdefault)')
    _lp.write_text(_t.replace(_old, _new), encoding='utf-8')
print('Launcher: FPS row shows 30 when unset, choices 30 / 60 (kr-fpsdefault)')

# kr-cheats (2026-12-24): the Cheat tab in the launcher (CheatScreen_kr.kt from kr_cheats_tab.kt), in the in-game menu
# (CheatPane_kr.java from kr_cheats_pane.java) and the badge over the game (CheatBadgeOverlay_kr.java), as WO3U's are;
# the runtime side is kr_android_patch.py kr-cheats (One Hit Kill, Infinite Health, Infinite Special, gow3data/cheats.state).
import shutil as _sh
for _src, _dst in (('kr_cheats_tab.kt', 'feature/mods/CheatScreen_kr.kt'),
                   ('kr_cheats_pane.java', 'game/drawer/CheatPane_kr.java'),
                   ('kr_cheats_badge.java', 'game/CheatBadgeOverlay_kr.java')):
    if not (here / _src).is_file():
        sys.exit(f'STOP: missing {here / _src}')
    _sh.copyfile(here / _src, _java / _dst)


def _kr_edit(path, fn):
    text = path.read_text(encoding='utf-8')
    new = fn(text)
    if new != text:
        path.write_text(new, encoding='utf-8')


def _kr_once(text, old, new, what):
    if text.count(old) != 1:
        sys.exit(f'STOP: {what}: found {text.count(old)}x (kr-cheats)')
    return text.replace(old, new)


def _kr_cheat_tab(t):
    if 'LauncherTab.CHEAT' in t:
        return t
    t = _kr_once(t, 'private enum class LauncherTab { HOME, SETTINGS, MODS, ABOUT }',
                 'private enum class LauncherTab { HOME, SETTINGS, MODS, CHEAT, ABOUT } // kr-cheats', 'LauncherTab')
    t = _kr_once(t, 'import com.gow3.android.feature.mods.ModsScreen\n',
                 'import com.gow3.android.feature.mods.ModsScreen\nimport com.gow3.android.feature.mods.CheatScreen\n', 'LauncherScreen import')
    t = _kr_once(t, '        LauncherTab.MODS -> ModsScreen()\n',
                 '        LauncherTab.MODS -> ModsScreen()\n        LauncherTab.CHEAT -> CheatScreen() // kr-cheats\n', 'LauncherScreen tab content')
    t = _kr_once(t, '            NavItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n',
                 '            NavItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n'
                 '            NavItem(LauncherTab.CHEAT, selectedTab == LauncherTab.CHEAT, "Cheat", "⚔", onTabSelected)\n', 'LauncherScreen bottom item')
    return _kr_once(t, '        RailItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n',
                    '        RailItem(LauncherTab.MODS, selectedTab == LauncherTab.MODS, stringResource(R.string.nav_mods), "☰", onTabSelected)\n'
                    '        Spacer(Modifier.height(10.dp))\n'
                    '        RailItem(LauncherTab.CHEAT, selectedTab == LauncherTab.CHEAT, "Cheat", "⚔", onTabSelected)\n', 'LauncherScreen rail item')


def _kr_cheat_drawer(t):
    if 'CheatPane' in t:
        return t
    t = _kr_once(t, '        registerPane(new ControlsPane(ctx, callbacks));\n',
                 '        registerPane(new ControlsPane(ctx, callbacks));\n        registerPane(new CheatPane(ctx)); // kr-cheats\n', 'GameDrawer pane')
    return _kr_once(t, '        if (pane instanceof ControlsPane) return DrawerTab.CONTROLS;\n',
                    '        if (pane instanceof ControlsPane) return DrawerTab.CONTROLS;\n'
                    '        if (pane instanceof CheatPane) return DrawerTab.CHEAT; // kr-cheats\n', 'GameDrawer tabOf')


_kr_edit(_java / 'ui/LauncherScreen.kt', _kr_cheat_tab)
_kr_edit(_java / 'game/drawer/DrawerTab.java', lambda t: t if 'CHEAT' in t else _kr_once(t,
         '    GRAPHICS,\n    CONTROLS\n', '    GRAPHICS,\n    CONTROLS,\n    CHEAT // kr-cheats\n', 'DrawerTab'))
_kr_edit(_java / 'game/drawer/DrawerTabSpec.java', lambda t: t if 'case CHEAT' in t else _kr_once(t,
         '            case CONTROLS: return new DrawerTabSpec(R.string.drawer_tab_controls, R.drawable.ic_gamepad);\n',
         '            case CONTROLS: return new DrawerTabSpec(R.string.drawer_tab_controls, R.drawable.ic_gamepad);\n'
         '            case CHEAT: return new DrawerTabSpec(R.string.kr_drawer_tab_cheat, R.drawable.ic_cheats); // kr-cheats\n', 'DrawerTabSpec'))
_kr_edit(_java / 'game/drawer/GameDrawer.java', _kr_cheat_drawer)
_kr_edit(_java / 'game/GameActivity.java', lambda t: t if 'CheatBadgeOverlay' in t else _kr_once(t,
         '        screen.addView(perfHud,frame(-1,-1,Gravity.CENTER));\n',
         '        screen.addView(perfHud,frame(-1,-1,Gravity.CENTER));\n'
         '        screen.addView(new CheatBadgeOverlay(this),frame(-1,-1,Gravity.CENTER)); // kr-cheats\n', 'GameActivity cheat badge'))
_kr_edit(_app / 'res/values/strings.xml', lambda t: t if 'kr_drawer_tab_cheat' in t else _kr_once(t, '</resources>',
         '    <!-- kr-cheats -->\n'
         '    <string name="kr_drawer_tab_cheat">Cheat</string>\n'
         '    <string name="kr_cheat_onehit">1 Hit Kill</string>\n'
         '    <string name="kr_cheat_health">Infinite Health</string>\n'
         '    <string name="kr_cheat_special">Infinite Special</string>\n</resources>', 'strings.xml cheats'))
print('Launcher: Cheat tab, in-game Cheat pane and badge (kr-cheats: One Hit Kill, Health, Special)')

# kr-english (2026-12-25): the ENGLISH PATCH card on the Patch tab: the player picks the fan patch kit they downloaded
# (vrieza's v102 kit, its .zip or its manifest.csv); the launcher patches the player's own game files into files/kr_mods
# (KrEnglishPatch.java from kr_english_patch.java: the kit's own VCDIFF decoder, apply_kit.py, MIT, ported) and the
# game reads that folder over its own (Gow3Prepare kr-mods: files/kr_mods is looked at too).
for _src, _dst in (('kr_english_patch.java', 'data/session/KrEnglishPatch.java'),
                   ('kr_english_card.kt', 'feature/mods/KrEnglishCard_kr.kt')):
    if not (here / _src).is_file():
        sys.exit(f'STOP: missing {here / _src}')
    _sh.copyfile(here / _src, _java / _dst)
_kr_edit(_java / 'feature/mods/ModsScreen.kt', lambda t: t if 'KrEnglishPatchCard' in t else _kr_once(t,
         '                PatchShadowRow(ini, !saving) { level -> // dw8-android-shadows6\n',
         '                KrEnglishPatchCard() // kr-english\n'
         '                PatchShadowRow(ini, !saving) { level -> // dw8-android-shadows6\n', 'ModsScreen English patch card'))


def _kr_english_prepare(t):
    if 'kr-english' in t:
        return t
    t = _kr_once(t, '        val krMods = krModsDir(gameDir, catalog.titleId, ini)\n',
                 '        val krMods = krModsDir(gameDir, catalog.titleId, ini, context) // kr-english\n', 'Gow3Prepare mods call')
    t = _kr_once(t, '    private fun krModsDir(gameDir: File, titleId: String, ini: Map<String, String>): File? {\n',
                 '    private fun krModsDir(gameDir: File, titleId: String, ini: Map<String, String>, context: Context): File? {\n',
                 'Gow3Prepare mods signature')
    return _kr_once(t, '            named?.let { File(it) },\n',
                    '            named?.let { File(it) },\n'
                    '            File(context.filesDir, "kr_mods").takeIf { File(it, ".kr-english").isFile }, // kr-english: the launcher\'s patch\n',
                    'Gow3Prepare mods candidates')


_kr_edit(_java / 'data/Gow3Prepare.kt', _kr_english_prepare)
print('Launcher: ENGLISH PATCH card on the Patch tab, the fan kit applied to your own game (kr-english)')


# kr-viewsafe (2026-12-25): kr_mods_view holds links to the game's folders. Kotlin's deleteRecursively follows
# links into folders, so a second launch emptied the linked game folders (files/bsr_pkg/app0, or the game folder
# itself) before deleting the links. The view is now removed without following links.
def _kr_viewsafe(t):
    if 'kr-viewsafe' in t:
        return t
    t = _kr_once(t, '        view.deleteRecursively(); view.mkdirs()\n',
                 '        krDeleteNoFollow(view); view.mkdirs() // kr-viewsafe\n', 'Gow3Prepare view delete')
    return _kr_once(t, '    /** kr-mods: links to the game\'s files with the mods\' eboot.bin, for the boot image (app storage). */\n',
                    '    /** kr-viewsafe: deletes a folder, removing links themselves and never what they point to. */\n'
                    '    private fun krDeleteNoFollow(file: File) {\n'
                    '        val link = java.nio.file.Files.isSymbolicLink(file.toPath())\n'
                    '        if (!link && file.isDirectory) file.listFiles()?.forEach { krDeleteNoFollow(it) }\n'
                    '        file.delete()\n'
                    '    }\n'
                    '    /** kr-mods: links to the game\'s files with the mods\' eboot.bin, for the boot image (app storage). */\n',
                    'Gow3Prepare no-follow delete')


_kr_edit(_java / 'data/Gow3Prepare.kt', _kr_viewsafe)
print('Launcher: mods view removed without following its links (kr-viewsafe)')


# kr-update (2026-12-25): an UPDATE card on About. A release build asks this port's GitHub releases for the latest
# version each time About opens; a newer one is downloaded and Android's installer opened. kr_update_card.kt.
if not (here / 'kr_update_card.kt').is_file():
    sys.exit(f'STOP: missing {here / "kr_update_card.kt"}')
_sh.copyfile(here / 'kr_update_card.kt', _java / 'feature/about/KrUpdateCard_kr.kt')
# kr-update-quina: the release a build is made after: KR_BASE (to test), DW8_VERSION, else the newest kr_release_v*.md
import os, re as _re
_vers = [tuple(map(int, m.group(1).split('.'))) for f in here.glob('kr_release_v*.md')
         if (m := _re.fullmatch(r'kr_release_v(\d+(?:\.\d+)+)\.md', f.name))]
_base = os.environ.get('KR_BASE') or os.environ.get('DW8_VERSION') or ('.'.join(map(str, max(_vers))) if _vers else '')
(_java / 'feature/about/KrBuild_kr.kt').write_text(
    'package com.gow3.android.feature.about\n\n// kr-update-quina: written by kr_launcher.py\n'
    f'internal object KrBuild {{ const val BASE = "{_base}" }}\n', encoding='utf-8')
print(f'Launcher: personal builds know they are from v{_base or "?"} (kr-update-quina)')
_kr_edit(_java / 'feature/about/AboutScreen.kt', lambda t: t if 'KrUpdateCard()' in t else _kr_once(t,
         '        BsrAboutCard() // bsr-android-about: version and credits instead of GitHub\n',
         '        BsrAboutCard() // bsr-android-about: version and credits instead of GitHub\n'
         '        KrUpdateCard() // kr-update\n', 'AboutScreen update card'))
_kr_edit(_app / 'AndroidManifest.xml', lambda t: t if 'REQUEST_INSTALL_PACKAGES' in t else _kr_once(t,
         '    <uses-permission android:name="android.permission.INTERNET" />\n',
         '    <uses-permission android:name="android.permission.INTERNET" />\n'
         '    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" /> <!-- kr-update -->\n',
         'manifest install permission'))
print('Launcher: UPDATE card on About: finds a new release on GitHub, downloads and installs it (kr-update)')
