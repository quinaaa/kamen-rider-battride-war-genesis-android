#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""kr-gamecheck: sizes and SHA-256 of the files of your own Kamen Rider Battride War Genesis dump (CUSA02716), for the
launcher's damage check of a game folder (wo3u_game_check.java, added by kr_launcher.py). Only reads the dump; the list holds no game data.
Left out: eboot.bin, sce_module/, sce_sys/ and right.sprx (they differ between dump tools).

    python3 kr_make_manifest.py [dump folder] [output]
"""
import hashlib
import sys
from pathlib import Path

game = Path(sys.argv[1] if len(sys.argv) > 1 else '/run/media/anisa/e98f7099-1fcf-4b2d-bf22-10f79ec537d7/PS4/CUSA02716')
out = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parent / 'kr_files.txt')
sfo = game / 'sce_sys/param.sfo'
if not sfo.is_file() or not (game / 'eboot.bin').is_file():
    sys.exit(f'STOP: bukan folder game: {game}')
data = sfo.read_bytes()
if b'CUSA02716' not in data:
    sys.exit(f'STOP: {game} bukan CUSA02716 (Kamen Rider Battride War Genesis)')
ver = '01.02' if b'01.02' in data else '01.00' if b'01.00' in data else None
if ver is None:
    sys.exit(f'STOP: versi {game} tidak dikenal (hanya 01.00 atau 01.02)')
files = []
for p in sorted(game.rglob('*')):
    rel = p.relative_to(game).as_posix()
    low = rel.lower()
    if not p.is_file() or low == 'eboot.bin' or low.endswith('right.sprx') or low.startswith(('sce_module/', 'sce_sys/')):
        continue
    files.append((p, rel, p.stat().st_size))
total = sum(s for _, _, s in files) or 1
done, shown, zero, lines = 0, -1, [], []
for p, rel, size in files:
    h, empty = hashlib.sha256(), size >= 4096
    with p.open('rb') as f:
        while block := f.read(4 << 20):
            h.update(block)
            empty = empty and block.count(0) == len(block)
            done += len(block)
            if done * 100 // total != shown:
                shown = done * 100 // total
                print(f'\r{shown}%', end='', flush=True)
    if empty:
        zero.append(rel)
    lines.append(f'{h.hexdigest()} {size} {rel}')
print()
if zero:
    sys.exit('STOP: file ini isinya nol semua di dump PC-mu (rusak), daftar tidak dibuat:\n  ' + '\n  '.join(zero[:20]))
if not lines:
    sys.exit('STOP: tidak ada file game di folder itu')
out.write_text(f'# kr-gamecheck: sha256 size path, CUSA02716 {ver}\n' + '\n'.join(lines) + '\n', encoding='utf-8')
print(f'{out}: {len(lines)} file, {total / 2**30:.2f} GB, versi {ver}')
