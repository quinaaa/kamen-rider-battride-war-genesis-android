# Credits and licences

This port is free software under the GNU General Public License, version 2 or (at your option) any later
version (LICENSE). It contains no game files: you play your own dump of the game.

- **gow3_android** by zFitness: the runtime (FEXCore x86-64 on ARM64, shadPS4's GPU) and the launcher this one is
  built from. GPL-2.0-or-later. https://github.com/zFitness/gow3_android
- **DW8XL PC Port / SanctuaryPort** by worrycloud23 (GPL-2.0): NGS2, ATRAC9, ulthreads, AvPlayer and GPU runtime work
  that the Dynasty Warriors 8 port and this one build on.
- **B4S-Android** by PotatoRecomp / DeZer04: the .pkg reader and the recompiler bridge. GPL-2.0-or-later.
- The Dynasty Warriors 8 XL, Warriors Orochi 3 Ultimate, Sengoku Basara 4 and Devil May Cry 4 SE ports (same author):
  launcher and runtime fixes.
- **shadPS4** (GPL-2.0-or-later), **FEX-Emu** (MIT), **Mesa** Turnip and PanVK drivers (MIT), SDL3 (zlib), FFmpeg (LGPL).
- **Bebas Neue** font by Dharma Type, SIL Open Font License 1.1 (bsr_bebas_neue_OFL.txt).
- **malisx2** by bmdhacks: a Vulkan driver for Arm Mali, offered in the launcher's driver downloads.
- **Sound (Ngs2 mixer)**: kr_ngs2_port.c is the Ngs2 mixer of the Kamen Rider Battride War Genesis PC port by
  robertoqimin (https://github.com/robertoqimin/battride-war-sousei-port, port/src/runtime_ngs2.c, GPL-2.0-or-later),
  used whole; only its symbol lookup is changed. kr_ngs2_libatrac9.diff is its change to LibAtrac9 (MIT).
- **English patch**: the launcher applies the fan English patch kit by vrieza that the player downloads
  (https://github.com/vrieza/kamen-rider-battride-war-genesis-english-patch). The kit and its translated text
  (CC BY-NC-SA 4.0) are not in this repository or the APK. The VCDIFF decoder in kr_english_patch.java is ported from
  the kit's apply_kit.py, MIT licence:

  > Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated
  > documentation files (the "Software"), to deal in the Software without restriction, including without limitation
  > the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
  > permit persons to whom the Software is furnished to do so, subject to the following conditions: The above copyright
  > notice and this permission notice shall be included in all copies or substantial portions of the Software.
  > THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED. (apply_kit.py, by vrieza)
- Launcher artwork: drawn by make_dw8_assets.py for this project (no game images).

Port by Quina.

Kamen Rider © Ishimori Production Inc. / Toei Company, Ltd.; the game © BANDAI NAMCO Entertainment Inc. Not
affiliated with or endorsed by Ishimori Production, Toei, BANDAI NAMCO Entertainment or Sony Interactive Entertainment.
