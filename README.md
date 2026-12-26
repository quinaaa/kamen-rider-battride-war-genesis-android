# Kamen Rider: Battride War Genesis on Android

Kamen Rider: Battride War Genesis (PS4, CUSA02716, v01.02) running natively on Android phones. The original x86-64
game code runs through FEXCore, graphics through Vulkan (Turnip, PanVK, malisx2 or the phone's driver), sound through
the runtime's NGS2 mixer.

This repository holds the releases (Android APK) and the source of the port: build scripts and the launcher's own
sources. **No game files, no game code and no game artwork are included or distributed.** You need your own dump of
the game from your own console. The port never connects to official servers.

## Status

| | |
|---|---|
| Boot, menus, story battles, movies | ✅ |
| Sound, music and movie sound | ✅ |
| Touch controls and gamepad | ✅ |
| FPS limit 30 / 60 (60 needs a fast phone in busy battles) | ✅ |
| Resolution 1080p / 720p / 540p / 480p / 360p | ✅ |
| Widescreen for screens wider than 16:9 (switch on Home; HUD and movies stretched) | ✅ |
| Shadows OFF / ON | ✅ |
| Load PKG (read straight from the .pkg) | ✅ |
| Damage check when a .pkg or game folder is loaded | ✅ |
| English patch: downloads and installs the fan kit by vrieza (Patch tab, one tap) | ✅ |
| Update check on About: downloads and installs a new release | ✅ |
| Cheats: 1 Hit Kill, Infinite Health, Infinite Special (single player, offline) | ✅ |
| Mali phones (malisx2, PanVK) | 🚧 slow in busy battles |

## Requirements

- Android phone with a Vulkan 1.3 driver (Qualcomm Adreno with Turnip recommended)
- 8 GB RAM or more recommended
- Your own dump of Kamen Rider: Battride War Genesis (CUSA02716, update 01.02)

## Install

1. Download the APK from [Releases](../../releases).
2. Install it and open the launcher.
3. Point the launcher to your CUSA02716 folder, or load your .pkg files (base game and the 01.02 update). It is checked
   for damage first. Launch stays off until the 01.02 update is in.
4. Optional, English: on the Patch tab press ENGLISH PATCH → DOWNLOAD & INSTALL. The launcher downloads the fan
   English patch kit by vrieza (https://github.com/vrieza/kamen-rider-battride-war-genesis-english-patch) and applies
   it to your own game; REMOVE goes back to Japanese.
5. Pick a resolution and the FPS limit (30 or 60) on Home, press Launch.

## Building

See BUILD.md. In short, next to `dmc_android/` (gow3_android with `patches/dmc_android.diff`) and `B4S-Android/`:

```fish
env DW8_VERSION=0.1.3 bash kr_android_apk.sh   # -> Kamen-Rider-Battride-War-Genesis-v0.1.3.apk
```

A personal build can carry a recompiled module made from your own executable (`kr_make_recomp.sh`); it is made from
the game's code, so it is for your own phones only and never part of a release or this repository.

## Credits and licence

- Based on gow3_android by zFitness (https://github.com/zFitness/gow3_android), GPL-2.0-or-later. This port's
  changes are under the same licence (LICENSE).
- DW8XL PC Port / SanctuaryPort by worrycloud23 (GPL-2.0): NGS2, ATRAC9, ulthreads, AvPlayer and GPU runtime work.
- B4S-Android by PotatoRecomp / DeZer04 (GPL-2.0-or-later): .pkg reader and recompiler bridge.
- The English patch kit and translation by vrieza (CC BY-NC-SA 4.0, not included); its VCDIFF decoder (MIT) is ported
  to the launcher.
- The Ngs2 sound mixer of the KR PC port by robertoqimin (https://github.com/robertoqimin/battride-war-sousei-port,
  GPL-2.0-or-later).
- Mesa (Turnip, PanVK), malisx2 by bmdhacks, FEX-Emu, shadPS4 and their contributors. More in NOTICE.md.

Kamen Rider © Ishimori Production Inc. / Toei Company, Ltd.; the game © BANDAI NAMCO Entertainment Inc. This project
is not affiliated with or endorsed by Ishimori Production, Toei, BANDAI NAMCO Entertainment or Sony Interactive
Entertainment.
