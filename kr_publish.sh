#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Publishes the source of a Kamen Rider Battride War Genesis Android release on GitHub. The release itself (title,
# notes from kr_release_v<version>.md and the APK) is made by Quina on github.com:
#   1. checks the APK (no recomp module, no game files)   2. kr_release_src.sh   3. commit and push the source
#   bash kr_publish.sh cek [version]     everything up to the commit; nothing leaves this PC
#   bash kr_publish.sh kirim [version]   pushes the source (the repository must exist on GitHub)
# Needs git and GitHub's own CLI (gh), signed in by you.
set -euo pipefail
here=$(cd -- "$(dirname -- "$0")" && pwd)
mode=${1:-} version=${2:-0.1.0}
case $mode in cek|kirim) ;; *) echo "Pakai: bash kr_publish.sh cek   lalu   bash kr_publish.sh kirim" >&2; exit 1 ;; esac
slug=quinaaa/kamen-rider-battride-war-genesis-android
repo=$here/kamen-rider-battride-war-genesis-android
apk=$here/Kamen-Rider-Battride-War-Genesis-v$version.apk
notes=$here/kr_release_v$version.md
stop() { echo "STOP: $*" >&2; exit 1; }
for f in "$apk" "$notes" "$here/kr_release_src.sh"; do [[ -f $f ]] || stop "tidak ada $f"; done
for f in kr_launcher.py kr_android_patch.py wo3u_game_check.java wo3u_game_check_ui.kt dw8_launcher.py dw8_android_patch.py; do
    [[ $apk -nt $here/$f ]] || stop "$f lebih baru dari APK: build ulang v$version dulu"
done

echo "== 1. Periksa APK v$version"
python3 - "$apk" <<'PY'
import re, sys, zipfile
names = zipfile.ZipFile(sys.argv[1]).namelist()
bad = [n for n in names if n.startswith('assets/quina/') or
       re.search(r'recomp\.so$|eboot|boot-linked|\.(pkg|prx|sprx|elf|at9)$|param\.sfo$|linkdata', n, re.I)]
if bad:
    sys.exit('STOP: APK berisi file yang tidak boleh dibagikan:\n  ' + '\n  '.join(bad[:20]))
print(f'   aman: {len(names)} file, tanpa modul recomp dan tanpa file game')
PY

echo "== 2. Source"
if [[ -d $repo/.git ]]; then
    git -C "$repo" fetch -q origin
    branch=$(git -C "$repo" symbolic-ref --short HEAD)
    # kr-publish-empty: a new, empty repository has no commits yet (nothing to compare)
    git -C "$repo" rev-parse -q --verify "origin/$branch" >/dev/null && git -C "$repo" rev-parse -q --verify HEAD >/dev/null &&
    [[ $(git -C "$repo" rev-list --count "HEAD..origin/$branch") != 0 ]] && {
        git -C "$repo" checkout -q -- . && git -C "$repo" merge -q --ff-only "origin/$branch" || stop "repo lokal dan GitHub berbeda; kirim pesan ini"; }
fi
bash "$here/kr_release_src.sh" "$version"
branch=$(git -C "$repo" symbolic-ref --short HEAD)
git -C "$repo" add -A
git -C "$repo" ls-files | grep -iE '\.(pkg|bin|elf|prx|sprx|apk|so)$' && stop "file di atas tidak boleh masuk repo"
if [[ $mode == cek ]]; then
    git -C "$repo" diff --cached --stat | tail -45
    echo "Cek selesai: belum ada yang dikirim. Kalau sudah cocok: bash kr_publish.sh kirim"
    exit 0
fi

echo "== 3. Kirim source ke GitHub"
command -v gh >/dev/null || stop "gh belum ada: sudo dnf install gh"
gh auth status >/dev/null 2>&1 || stop "gh belum login: jalankan  gh auth login  (pilih GitHub.com, HTTPS, Login with a web browser)"
if ! git -C "$repo" diff --cached --quiet; then
    git -C "$repo" -c user.name=Quina -c user.email=78316456+quinaaa@users.noreply.github.com commit -q \
        -m "Kamen Rider Battride War Genesis for Android v$version (source)"
fi
git -C "$repo" -c credential.helper= -c 'credential.helper=!gh auth git-credential' push origin "HEAD:$branch"

echo "== 4. Selesai: source v$version ada di https://github.com/$slug"
echo "Buat rilisnya di https://github.com/$slug/releases/new :"
echo "  tag v$version, judul: Kamen Rider Battride War Genesis for Android v$version"
echo "  isi: $notes"
echo "  file: $apk"
echo "  SHA-256: $(sha256sum "$apk" | cut -d' ' -f1)"
