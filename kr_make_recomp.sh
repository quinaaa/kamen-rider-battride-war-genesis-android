#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Makes the personal recomp module of Kamen Rider Battride War Genesis (CUSA02716 01.02) from YOUR OWN dump, with
# B4S-Android's static recompiler (PotatoRecomp / DeZer04, GPL-2.0-or-later), as wo3u_make_recomp.sh does for WO3U:
#   1. boot image: PS4/kr_android_out/boot-linked.bin (kr_android_run.sh) copied as PS4/kr_recomp/boot-bb.bin
#   2. lift: B4S-Android/tools/recomp/lifter/lift.py -> PS4/kr_recomp_src (generated C)
#   3. compile: B4S-Android/tools/recomp/build_module.sh (Android NDK, arm64) -> PS4/kr_recomp/recomp.so
# kr_android_apk.sh then puts recomp.so into the personal APK (com.lxnis.kr.quina), for your own phones only.
#   bash kr_make_recomp.sh              everything (a lift already made is reused)
#   KR_RELIFT=1 bash kr_make_recomp.sh  lift again
# NEVER share or publish kr_recomp/, kr_recomp_src/, boot-linked.bin or eboot.elf: they are made from the game.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
ps4=$(cd -- "$here/../PS4" && pwd)
b4s=$here/B4S-Android
gameout=$ps4/kr_android_out
mod=$ps4/kr_recomp
src=$ps4/kr_recomp_src
[[ -f $b4s/tools/recomp/lifter/lift.py ]] || { echo "Tidak ada: $b4s/tools/recomp/lifter/lift.py" >&2; exit 1; }
for f in eboot.elf boot-linked.bin; do
    [[ -f $gameout/$f ]] || { echo "Tidak ada: $gameout/$f (jalankan dulu: bash kr_android_run.sh)" >&2; exit 1; }
done
if [[ -z ${NDK:-} ]]; then
    NDK=$(ls -d "$HOME"/Android/Sdk/ndk/* 2>/dev/null | tail -n 1)
    export NDK
fi
[[ -n $NDK && -d $NDK ]] || { echo "NDK tidak ditemukan (Android/Sdk/ndk)" >&2; exit 1; }
mkdir -p "$mod"

echo "== 1. Boot image (BBPROBE5)"
label=$(head -c 8 "$gameout/boot-linked.bin")
case $label in
    G3PROBE5|BBPROBE5) ;;
    *) echo "STOP: boot-linked.bin berlabel '$label', bukan G3PROBE5" >&2; exit 1 ;;
esac
if [[ ! -f $mod/boot-bb.bin || $gameout/boot-linked.bin -nt $mod/boot-bb.bin ]]; then
    { printf BBPROBE5; tail -c +9 "$gameout/boot-linked.bin"; } > "$mod/boot-bb.bin.tmp"
    mv -f "$mod/boot-bb.bin.tmp" "$mod/boot-bb.bin"
    KR_RELIFT=1
fi
echo "boot-bb.bin: $(du -h "$mod/boot-bb.bin" | cut -f1)"

echo "== 2. Lift eboot -> C ($src)"
# dw8-android-rcp: B4S's lifter escaped vrsqrtps/vrcpps (and the ss forms) to FEX: 1030 sites in DW8XL, about
# 90,000 escapes a second in battle. They are computed here as FEX computes them (exact 1/sqrt(x), 1/x).
# Added to B4S-Android's lifter (emit_vec.py) once; a lift made before is redone.
emitvec=$b4s/tools/recomp/lifter/emit_vec.py
if ! grep -q 'dw8-android-rcp' "$emitvec"; then
    cat >> "$emitvec" <<'PY'


# dw8-android-rcp (Quina, for Dynasty Warriors 8 XL): vrsqrt*/vrcp* are approximations on the Jaguar (12 bits);
# computed exactly here, as FEX does, instead of escaping to FEX at every one.
@handler('vrsqrtps', 'vrcpps')
def h_dw8_vrcpps(L, i):
    d, s = i.ops
    idx, n = vreg(d)
    e = 'b4s_fdiv32(1.0f, b4s_fsqrt32(t.f32[q]))' if 'rsqrt' in i.m else 'b4s_fdiv32(1.0f, t.f32[q])'
    L.emit(f'{{ B4SVec t = {vsrc(L, s, n * 4)}; B4SVec r = b4s_v_zero(); '
           f'for (int q = 0; q < {n}; q++) r.f32[q] = {e}; {L.xw(idx)} = r; }}')


@handler('vrsqrtss', 'vrcpss')
def h_dw8_vrcpss(L, i):
    d, a, b = i.ops
    xa = L.xr(vreg(a)[0])
    e = 'b4s_fdiv32(1.0f, b4s_fsqrt32(y))' if 'rsqrt' in i.m else 'b4s_fdiv32(1.0f, y)'
    L.emit(f'{{ float y = {fsrc(L, b, False)}; {L.xw(vreg(d)[0])} = b4s_ss({xa}, {e}); }}')
PY
    echo "Lifter: vrsqrtps/vrcpps native (dw8-android-rcp)"
    KR_RELIFT=1
fi
if [[ ${KR_RELIFT:-0} != 0 || ! -f $src/manifest.jsonl ]]; then
    rm -rf "${src:?}.new"
    python3 "$b4s/tools/recomp/lifter/lift.py" --eboot "$gameout/eboot.elf" --image "$mod/boot-bb.bin" \
        --funcs all --out "$src.new" --jobs "${JOBS:-8}" 2>&1 | tee "$mod/lift.log" | tail -n 5
    [[ -f $src.new/manifest.jsonl ]] || { echo "STOP: lift gagal (lihat $mod/lift.log)" >&2; exit 1; }
    rm -rf "${src:?}"
    mv "$src.new" "$src"
else
    echo "Lift lama dipakai ($(wc -l < "$src/manifest.jsonl") fungsi; KR_RELIFT=1 untuk lift ulang)"
fi

# kr-60fps: the function holding the 60 FPS site (kr_60fps.xml: 0x24a8dd, the main loop's frame limiter 0x24a8b0) and
# the launcher's no-op resolution line (0x24a8c8) stays out of the module and runs under FEX, so the byte the runtime
# writes (KR_60FPS, kr-android-60fps) takes effect when recompiled code calls it.
patch_funcs=$(python3 -I - "$src/manifest.jsonl" "$here/kr_60fps.xml" <<'PY'
import bisect, json, re, sys
funcs = sorted((int(j['off'], 16), int(j['off'], 16) + int(j['size'])) for j in map(json.loads, open(sys.argv[1])))
starts = [f[0] for f in funcs]
sites = list(range(0x24a8c8, 0x24a8c9))
# kr-recomp-excl (2026-12-23, Redmi 24018RPACG, game stopped 139): native code of these functions never returned to the
# bridge (FEX entered their bodies: 0x6a1800 / 0x6a1b60 / 0x6a1e70 in a loop on runTaskMain, one host frame more each
# time, until the stack ran out; 0x5e7390 at a TLS read). They and their look-alikes (same body: 0x2fc6cc ...) run under FEX.
sites += [0x5e73c2, 0x6a1af1, 0x6a1dfa, 0x6a1e70, 0x3046af, 0x579b04,
          0x2fc6cc, 0x2fc79c, 0x6a16e7, 0x6a1824, 0x6a2d3d, 0x6a2e6d, 0x6a2f9d, 0x6a30cd]
# kr-recomp-excl2 (KR3, before the first battle): 0x125810 handed FEX the middle of 0x1f9eb0 (0x1f9f28) in a loop.
sites += [0x125810, 0x1f9f28, 0x134e3d]
# kr-recomp-excl3 (KR60, 540p 60 FPS, game stopped 139): 0x362a00 handed FEX the middle of 0x307490 (0x30755c) and came
# back with a wrong rsp and rbx (guest fault at 0x353ec0).
sites += [0x362a00, 0x30755c]
# kr-android-wide (2026-12-24): the camera constructor 0x3019c0 (its 16:9 aspect at 0x301a38) runs under FEX, so the
# aspect the runtime writes (KR_WIDE) takes effect.
sites += [0x301a38]
# kr-recomp-bridge (2026-12-24, KR 60 FPS on a Dimensity 9400+, twice at the same place with two drivers): native code
# jumped into the body of 0x3256f0 (0x3260d7, a jump the lifter could not follow), then the code entered at 0x26b9b0
# never returned to the bridge and the module crashed (signal 11). These functions run under FEX.
sites += [0x3256f0, 0x3260d7, 0x26b9b0]
# kr-cheats (2026-12-24): the damage function 0x5158d0 runs under FEX, so the One Hit Kill / Infinite Health jump the runtime
# writes at 0x5158ee (kr_android_patch.py kr-cheats) takes effect.
sites += [0x5158ee]
# kr-cheats-ohk (2026-12-24, phone: Infinite Health and Special worked, One Hit Kill not): One Hit Kill reads the attacker
# from the hit function 0x5134c0's own frame (return 0x513d95, rbp-0x50), which its recompiled form does not keep as the
# game does; it runs under FEX too.
sites += [0x513d90]
# kr-recomp-bridge2 (2026-12-25, tester Xiaomi SM8150, twice at the same place in battle): native code jumped into the
# body of 0x27cd70 (0x27ce2f), then the code entered at 0x26c3a0 never returned to the bridge and the module crashed
# (signal 11, stopped 139). These functions run under FEX.
sites += [0x27cd70, 0x27ce2f, 0x26c3a0, 0x2689c0]
# kr-recomp-bridge3 (2026-12-25, tester Xiaomi SM8735, after loading a save): 0x1e6540 jumped into its own body
# (0x1e6709, run under FEX as an escape), then the module faulted (signal 11, address 0x37aa11228a0b4700).
sites += [0x1e6540, 0x1e6709]
for m in re.finditer(r'<Line Type="(\w+)" Address="0x([0-9a-fA-F]+)" Value="(?:0x)?([0-9a-fA-F]+)"', open(sys.argv[2]).read()):
    addr, size = int(m.group(2), 16), max(1, len(m.group(3)) // 2)
    sites.extend(range(addr, addr + size))
hit = set()
for a in sites:
    i = bisect.bisect_right(starts, a) - 1
    if i >= 0 and a < funcs[i][1]:
        hit.add(funcs[i][0])
# kr-recomp-auto (2026-12-25): every 139 the recomp module had so far was the same kind: recompiled code went into the
# MIDDLE of another function (0x3260d7 in 0x3256f0, 0x27ce2f in 0x27cd70), which the bridge cannot enter with the
# right frame. All such pairs are found here from the lift's own manifest: a function whose tail jump lands inside
# another function's body (not at its start), and that other function, both run under FEX. KR_RECOMP_AUTO=0: off.
import os
auto, mids = set(), set()
if os.environ.get('KR_RECOMP_AUTO', '1') != '0':
    startset = set(starts)
    for j in map(json.loads, open(sys.argv[1])):
        f = int(j['off'], 16)
        for tj in j.get('tail_jumps') or []:
            tgt = int(str(tj), 16) if isinstance(tj, str) else int(tj)
            if tgt in startset:
                continue
            i = bisect.bisect_right(starts, tgt) - 1
            if i >= 0 and tgt < funcs[i][1] and funcs[i][0] != f:
                auto.add(f); auto.add(funcs[i][0]); mids.add(tgt)
        if j.get('nonlocal_rsp'):
            auto.add(f)
        # an indirect jump the lifter could not resolve can land in the middle of its own function at run time; every
        # function the 139s entered in the middle (0x27cd70, 0x3256f0, 0x6a1800, 0x6a1b60) has one. About 2 % of the code.
        # Off by default (KR_RECOMP_INDIRECT=1 turns it on): on a Pixel 7 Pro it made 20-60x more calls between the
        # module and FEX in battle (6.7 million in 10 s instead of 0.1-0.3), and the frame rate fell.
        if j.get('jmp_indirect') and os.environ.get('KR_RECOMP_INDIRECT', '0') != '0':
            auto.add(f)
    for k in (0x27cd70, 0x3256f0, 0x6a1800, 0x6a1b60):
        print(f'auto: {hex(k)} (a 139 so far): {"FEX" if k in auto | hit else "NOT caught"}', file=sys.stderr)
    print(f'auto: {len(auto)} functions to FEX ({len(mids)} jumps into another function\'s body), '
          f'{len(auto - hit)} new', file=sys.stderr)
    hit |= auto
print(' '.join(hex(h) for h in sorted(hit)))
PY
)
echo "Fungsi tetap FEX: $(wc -w <<< "$patch_funcs") (patch, daftar manual dan kr-recomp-auto)"
[[ $(wc -w <<< "$patch_funcs") -ge 2 ]] || { echo "STOP: fungsi patch 60 FPS tidak ditemukan di manifest" >&2; exit 1; }

echo "== 3. Compile modul (NDK $(basename "$NDK"), ${JOBS:-8} job; lama)"
[[ ! -f $mod/recomp.so ]] || cp -f "$mod/recomp.so" "$mod/recomp.so.lama"
env EXCLUDE="${EXCLUDE:-} $patch_funcs" JOBS="${JOBS:-8}" bash "$b4s/tools/recomp/build_module.sh" "$src" "$mod/recomp.so" \
    2>&1 | tee "$mod/build.log" | tail -n 5
[[ -f $mod/recomp.so && $(stat -c %s "$mod/recomp.so") -gt 1048576 ]] || { echo "STOP: recomp.so tidak jadi (lihat $mod/build.log)" >&2; exit 1; }
echo "Selesai: $mod/recomp.so ($(du -h "$mod/recomp.so" | cut -f1)), $(wc -l < "$src/manifest.jsonl") fungsi"
echo "Jangan dibagikan. Build APK: bash kr_android_apk.sh install"
