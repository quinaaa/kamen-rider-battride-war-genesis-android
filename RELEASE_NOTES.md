Kamen Rider: Battride War Genesis (PS4, CUSA02716 v01.02) on Android. Version 0.1.1.

**No game files are included.** Use your own dump of the game. The port never connects to official servers.

### New in 0.1.1

**English patch, installed from the launcher**
- Patch tab → **ENGLISH PATCH** → **INSTALL**, then pick the fan English patch kit by **vrieza** that you downloaded:
  https://github.com/vrieza/kamen-rider-battride-war-genesis-english-patch (the v102 kit). Its **.zip** works as downloaded;
  an extracted kit works too (pick its `manifest.csv`).
- The kit is applied to **your own** Japanese 1.02 game, from a folder or straight from your **.pkg** files (nothing is
  extracted). Every file is checked against the kit's checksums before and after; if your game is not the unmodified
  1.02 dump, nothing is changed and the launcher tells you which file differs.
- **REMOVE** brings the game back to Japanese. The kit's optional extras are not applied.
- Translation by vrieza, CC BY-NC-SA 4.0. The kit is not included in this APK or this repository: download it from
  vrieza's page. The movies and the trophies stay Japanese (as in the kit).

**Cheats** (single player, offline)
- New **Cheat** tab in the launcher and in the in-game menu, with a small badge on screen while one is on:
  - **1 Hit Kill**: every hit of yours takes the enemy's HP to zero (hits by allies stay as they are).
  - **Infinite Health**: your rider loses no HP.
  - **Infinite Special**: your rider's special gauge stays full.
- All off until you turn them on; they change live while you play.

**Fixes**
- The FPS row on Home showed 60 before it was ever set, while the game ran at 30. It now shows what the game gets and
  offers 30 and 60 only.

### What's in it (from 0.1.0)
- Load Folder or **Load PKG**, damage check of the game, update 01.02 required.
- Resolution 1080p / 720p / 540p / 480p / 360p, Widescreen switch, Shadows OFF / ON, FPS limit 30 or 60.
- GPU driver picker with downloads for Turnip (Adreno), PanVK and malisx2 (Mali).

### Known issues
- Mali phones are slow in busy battles (about 20 FPS on a Pixel 7 Pro at 540p). The system driver of the Pixel 7 Pro does not start the game: use malisx2 or PanVK.
- Phones with Android's older kernels (4.9, e.g. Snapdragon 712 phones) stop at start; 3-4 GB RAM is not enough.
- On some Adreno tablets one short flash can show once in a battle.
- Widescreen stretches the HUD and the movies. With the English patch some texts may be too wide for their boxes (see the kit's notes).

### Requirements
- Android phone with a Vulkan 1.3 driver (Qualcomm Adreno with Turnip recommended; Mali with malisx2 or PanVK works but is slower).
- 8 GB RAM or more recommended.
- Your own dump of Kamen Rider: Battride War Genesis (CUSA02716, update 01.02).

### Install
1. Download the APK below and install it (it updates 0.1.0; your settings and saves stay).
2. Open the launcher, set your CUSA02716 folder or load your .pkg files (base game and update 01.02).
3. Optional: Patch tab → ENGLISH PATCH → INSTALL, pick the kit's .zip.
4. Pick a resolution and the FPS limit on Home, press Launch.

### Source
The source of this release (build scripts, launcher, runtime changes) is in this repository: SOURCES.md, BUILD.md, `patches/`. GPL-2.0-or-later.

### Support
If this port helps you, you can support my work. Donations are for my time on the open-source launcher and runtime patches; they don't buy the game, any game files or any feature.

- Saweria (QRIS, GoPay, OVO, DANA; for Indonesia): https://saweria.co/quinaport
- PayPal: https://paypal.me/anisadanial
- USDT on Solana (SPL, send on the Solana network only): `9xAs88mShwMJ1WykfyN7Yyma8Q9ryK9zcvJe9C8ewpks`

---
Based on gow3_android by zFitness (GPL-2.0-or-later): https://github.com/zFitness/gow3_android. DW8XL PC Port / SanctuaryPort by worrycloud23 (GPL-2.0). B4S-Android by PotatoRecomp / DeZer04 (GPL-2.0-or-later). Mesa (Turnip, PanVK), malisx2 by bmdhacks, the English patch kit by vrieza (its VCDIFF decoder, MIT, ported to the launcher), FEX-Emu, shadPS4 and their contributors. Kamen Rider © Ishimori Production Inc. / Toei Company, Ltd.; the game © BANDAI NAMCO Entertainment Inc. Not affiliated with or endorsed by Ishimori Production, Toei, BANDAI NAMCO Entertainment or Sony Interactive Entertainment.
