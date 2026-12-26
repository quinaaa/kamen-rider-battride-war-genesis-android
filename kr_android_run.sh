#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Runs Kamen Rider Battride War Genesis (CUSA02716) on the desktop build of dmc_android
# (bash dmc_android_build.sh, after the other ports' patches and kr_android_patch.py).
# Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android).
#   bash kr_android_run.sh            play
#   bash kr_android_run.sh --check    only list imports the runtime still lacks (--check-imports)
# Log: $out/run.log
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
repo=${KR_REPO:-$here/dmc_android}
game=${KR_GAME:-/run/media/anisa/e98f7099-1fcf-4b2d-bf22-10f79ec537d7/PS4/CUSA02716}
out=${KR_OUT:-/run/media/anisa/201b851b-6d87-4a19-9a80-f5643a1f35a8/PS4/kr_android_out}
user=${KR_USER:-/run/media/anisa/201b851b-6d87-4a19-9a80-f5643a1f35a8/PS4/kr_android_user}
probe=${KR_PROBE:-$repo/out/desktop/dmc-probe}
scripts=${KR_SCRIPTS:-$repo/scripts}
[[ -x $probe ]] || { echo "Belum di-build: bash $here/dmc_android_build.sh $repo" >&2; exit 1; }
[[ -f $repo/src/runtime_kr.c ]] || { echo "Patch Kamen Rider belum dipasang: cd $repo; python3 $here/kr_android_patch.py" >&2; exit 1; }
[[ -f $game/eboot.bin ]] || { echo "Folder game tidak berisi eboot.bin: $game" >&2; exit 1; }
mkdir -p "$out" "$user/gpu"

# Own GPU cache folder and settings file.
export GOW3_GPU_USER_DIR=$user/gpu
export GOW3_CONFIG=${GOW3_CONFIG:-$user/kr.ini}
# kr-hud: the performance overlay (FPS, frame time, GPU, CPU) in a corner; KR_HUD=0 hides it.
touch "$GOW3_CONFIG"
if grep -q '^show_fps=' "$GOW3_CONFIG"; then
    sed -i "s/^show_fps=.*/show_fps=$([[ ${KR_HUD:-1} == 1 ]] && echo 1 || echo 0)/" "$GOW3_CONFIG"
else
    echo "show_fps=$([[ ${KR_HUD:-1} == 1 ]] && echo 1 || echo 0)" >> "$GOW3_CONFIG"
fi
# The safe GPU settings every new port starts with: record on the calling thread, no pipelined
# draw stage, none of GoW3's frame features.
export GOW3_VK_RECORD_THREAD=${GOW3_VK_RECORD_THREAD:-0}
export GOW3_DRAW_PIPE=${GOW3_DRAW_PIPE:-0}
export GOW3_UPSCALER=${GOW3_UPSCALER:-off}
export GOW3_OBJECT_MOTION=${GOW3_OBJECT_MOTION:-0}
# kr-movie-gain (2026-12-23): the opening movie's sound (AvPlayer, audio port 1, stereo) was much quieter than the
# menu (Ngs2, port 0), as in DMC4SE. x4 as there was too loud (cutscenes and the other sounds on that port,
# 2026-12-23): x2. GOW3_AUDIO_PORT_GAIN=1=1.0 turns it off.
export GOW3_AUDIO_PORT_GAIN=${GOW3_AUDIO_PORT_GAIN:-1=2.0}
echo "Kamen Rider: movie sound (port 1) gain ${GOW3_AUDIO_PORT_GAIN}"
# kr-movie-hold (2026-12-23): frames of an earlier shot flickered back after each cut of the opening movie; the
# last 3 buffers the game took are kept from the decoder (kr_android_patch.py, kr-android-avhold). KR_AV_HOLD=0: off.
export KR_AV_HOLD=${KR_AV_HOLD:-3}
# The host Ngs2 mixer (as Basara and DMC4): without it every sound bank is refused (silence).
export GOW3_NGS2=${GOW3_NGS2:-1}
# Music: loop points that count the ATRAC9 delay; the game's own volumes; no DMC4 music boost.
export GOW3_NGS2_LOOP_DELAY=${GOW3_NGS2_LOOP_DELAY:-1} GOW3_NGS2_MATRIX_FIT=${GOW3_NGS2_MATRIX_FIT:-1}
export DMC4_SFX_GAIN=${DMC4_SFX_GAIN:-1.0} DMC4_BGM_GAIN=${DMC4_BGM_GAIN:-1.0}
# kr-pad (2026-12-23): the menu's cursor sounds are made for the controller's speaker (the 1-channel Ngs2 buffer,
# audio port 17): played through the speakers too (no doubled sounds heard). DMC4_PAD_GAIN=0: silent again.
export DMC4_PAD_GAIN=${DMC4_PAD_GAIN:-1.0}
# kr-android-at9wait (2026-12-26): a stream piece that does not decode is skipped at once, not after a 2 s wait
# (the silence at every loop of a track). GOW3_NGS2_AT9_WAIT=400: the old wait.
export GOW3_NGS2_AT9_WAIT=${GOW3_NGS2_AT9_WAIT:-0}
# kr-android-ngs2part (2026-12-26): the music's 2 x 4 matrix into the 8-channel mastering voice is applied (it was left
# out: the music at 1.0 instead of 0.15, ~16 dB over the menu sounds). GOW3_NGS2_MATRIX_PARTIAL=0: as before.
export GOW3_NGS2_MATRIX_PARTIAL=${GOW3_NGS2_MATRIX_PARTIAL:-1}
# kr-android-ngs2port (2026-12-26): the sound through the Ngs2 mixer of the KR PC port by robertoqimin
# (src/runtime_ngs2_kr.c, from kr_ngs2_port.c). KR_NGS2_PORT=0: our mixer.
export KR_NGS2_PORT=${KR_NGS2_PORT:-1}
# kr-lfe (2026-12-23): more of the LFE channel in left/right (the bass was there at 0.5, but weak).
export GOW3_LFE_FOLD=${GOW3_LFE_FOLD:-0.8}
export GOW3_TOGGLE_FILE=$out/toggles.txt
# kr-reso (2026-12-23): KR_RES=360p|480p|540p|720p (or <W>x<H>) draws the 3D scene into smaller proxies and scales
# it up, as WO3U's 360p-720p: GOW3_SCENE_LAYOUT=wo3u (the scene starts at the first pass with a single-sample
# screen-size depth) and WO3U's toggles (scene proxies on, prepared resources off). GOW3_SCENE_DEBUG=<file> shows why
# a pass stays native. Without KR_RES: native 1920x1080.
case ${KR_RES:-} in
    360p) KR_RES=640x360 ;; 480p) KR_RES=854x480 ;; 540p) KR_RES=960x540 ;; 720p) KR_RES=1280x720 ;;
esac
if [[ -n ${KR_RES:-} ]]; then
    export GOW3_SCENE_RES=$KR_RES GOW3_SCENE_LAYOUT=${GOW3_SCENE_LAYOUT:-wo3u}
    echo "${KR_TOGGLES:-576034141791858688}" > "$GOW3_TOGGLE_FILE"
    echo "Kamen Rider: scene proxies $GOW3_SCENE_RES (layout $GOW3_SCENE_LAYOUT)"
else
    echo "${KR_TOGGLES:-576456354256920576}" > "$GOW3_TOGGLE_FILE"
fi

# kr-android-overlay (2026-12-24): KR_MODS=<folder> (default ../PS4/CUSA02716-mods when it exists: the fan English
# patch's apply_kit.py output) is read over the game folder (GOW3_APP0_OVERLAY); KR_MODS=0: the plain game. Its
# eboot.bin (translated strings, same code) is the one linked: a folder of links to the game with that eboot.
mods=${KR_MODS:-$(cd -- "$here/../PS4" 2>/dev/null && pwd)/CUSA02716-mods}
[[ $mods != 0 && -d $mods ]] || mods=
link_game=$game
if [[ -n $mods ]]; then
    export GOW3_APP0_OVERLAY=$mods
    if [[ -f $mods/eboot.bin ]]; then
        link_game=$out/game_view
        rm -rf "$link_game"; mkdir -p "$link_game/sce_sys"
        for e in "$game"/*; do [[ $(basename "$e") == eboot.bin || $(basename "$e") == sce_sys ]] || ln -s "$e" "$link_game/"; done
        for e in "$game"/sce_sys/*; do ln -s "$e" "$link_game/sce_sys/"; done
        ln -s "$mods/eboot.bin" "$link_game/eboot.bin"
        [[ ! -f $mods/sce_sys/param.sfo ]] || ln -sf "$mods/sce_sys/param.sfo" "$link_game/sce_sys/param.sfo"
    fi
    echo "Kamen Rider: mods over the game from $mods"
fi
# sce_module has libc.prx and libSceFios2.prx only (link_libc.py not needed). Linked again when
# the eboot (or which eboot: the game's or the mods'), the linker or the runtime is newer than the image.
if [[ ! -f $out/boot-linked.bin || $link_game/eboot.bin -nt $out/boot-linked.bin || $scripts/link_modules.py -nt $out/boot-linked.bin || $probe -nt $out/boot-linked.bin ||
      $(cat "$out/eboot.src" 2>/dev/null) != $(readlink -f "$link_game/eboot.bin") ]]; then
    python3 "$scripts/prepare.py" "$link_game" --out "$out"
    python3 "$scripts/link_modules.py" "$link_game" --out "$out" --modules libc.prx libSceFios2.prx
    readlink -f "$link_game/eboot.bin" > "$out/eboot.src"
fi
python3 "$scripts/content_profile.py" "$game" --out "$out" --sku full
args=("$out/boot-linked.bin" --content-profile "$out/content.bin" --app0 "$game" --user "$user" --timeout 0)
# kr-60fps: KR_60FPS=1 runs the main loop's frame limiter at 60 instead of 30 (kr_60fps.xml -> patches.bin).
if [[ ${KR_60FPS:-0} == 1 && ${1:-} != --check ]]; then
    if python3 - "$repo" "$out" "$here/kr_60fps.xml" <<'PY'
import sys
from pathlib import Path
repo, out, xml = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(repo / 'scripts'))
import patches
elf = (out / 'eboot.elf').read_bytes()
skipped = {}
writes = patches.compile_patches(xml, ['60 FPS'], '01.02', patches.eboot_segments(elf),
                                 image=patches.eboot_image(elf), skipped=skipped)
for name, why in skipped.items():
    print(f'Kamen Rider patches: {name} skipped: {why}')
patches.write_patches(out, writes)
print(f'Kamen Rider patches: 60 FPS; {len(writes)} writes -> {out / "patches.bin"}')
sys.exit(0 if writes else 1)
PY
    then
        args+=(--patches "$out/patches.bin")
    fi
fi
[[ ${1:-} == --check ]] && args+=(--check-imports)
cd "$out"
set +e
{
    echo "Kamen Rider: GOW3_VK_RECORD_THREAD=$GOW3_VK_RECORD_THREAD GOW3_DRAW_PIPE=$GOW3_DRAW_PIPE GOW3_UPSCALER=$GOW3_UPSCALER toggles=$(cat "$GOW3_TOGGLE_FILE")"
    "$probe" "${args[@]}"
} 2>&1 | tee "$out/run.log"
status=${PIPESTATUS[0]}
echo "Exit: $status (log: $out/run.log)"
exit "$status"
