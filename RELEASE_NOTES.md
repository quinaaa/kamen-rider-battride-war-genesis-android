Kamen Rider: Battride War Genesis (PS4, CUSA02716 v01.02) on Android. First release.

**No game files are included.** Use your own dump of the game. The port never connects to official servers.

### What's in it

**Launcher**
- The launcher of the Dynasty Warriors 8 XL and Warriors Orochi 3 ports, with its own artwork (no game images in the APK).
- Load Folder or **Load PKG** (the game is read straight from your .pkg files, nothing is extracted).
- The game folder or .pkg is checked for damage when you load it.
- Update 01.02 is required: Home asks for it, and LAUNCH stays off until it is in.
- GPU driver picker on Home, with downloads for Turnip (Adreno), PanVK and **malisx2** (Mali). A driver you download or import is selected at once.

**Graphics**
- Resolution on Home: **1080p / 720p / 540p / 480p / 360p** (below 1080p the 3D scene is drawn smaller and scaled to the screen).
- **Widescreen** switch on Home for screens wider than 16:9: the camera shows more at the sides. The HUD and the movies are stretched for now.
- **Shadows OFF / ON** on the Patch tab. OFF draws about 25-30% less in busy battles (+5 to 8 FPS on the test tablet).

**Frame rate**
- **FPS limit 30 or 60** on Home. 60 runs the game's own frame limiter at 60. Busy battles need a fast phone: on the test tablet 540p at 60 gives 51-59 FPS in battle with shadows off.

**Sound**
- Battle music, movie sound and the controller-speaker sounds (played through the phone's speakers).

### Known issues
- Mali phones are slow in busy battles (about 20 FPS on a Pixel 7 Pro at 540p). The system driver of the Pixel 7 Pro does not start the game: use malisx2 or PanVK.
- On some Adreno tablets one short flash can show once in a battle.
- Widescreen stretches the HUD and the movies.

### Requirements
- Android phone with a Vulkan 1.3 driver (Qualcomm Adreno with Turnip recommended; Mali with malisx2 or PanVK works but is slower).
- 8 GB RAM or more recommended.
- Your own dump of Kamen Rider: Battride War Genesis (CUSA02716, update 01.02).

### Install
1. Download the APK below and install it.
2. Open the launcher, set your CUSA02716 folder or load your .pkg files (base game and update 01.02).
3. Pick a resolution and the FPS limit on Home, press Launch.

### Source
The source of this release (build scripts, launcher, runtime changes) is in this repository: SOURCES.md, BUILD.md, `patches/`. GPL-2.0-or-later.

### Support
If this port helps you, you can support my work. Donations are for my time on the open-source launcher and runtime patches; they don't buy the game, any game files or any feature.

- Saweria (QRIS, GoPay, OVO, DANA; for Indonesia): https://saweria.co/quinaport
- PayPal: https://paypal.me/anisadanial
- USDT on Solana (SPL, send on the Solana network only): `9xAs88mShwMJ1WykfyN7Yyma8Q9ryK9zcvJe9C8ewpks`

---
Based on gow3_android by zFitness (GPL-2.0-or-later): https://github.com/zFitness/gow3_android. DW8XL PC Port / SanctuaryPort by worrycloud23 (GPL-2.0). B4S-Android by PotatoRecomp / DeZer04 (GPL-2.0-or-later). Mesa (Turnip, PanVK), malisx2 by bmdhacks, FEX-Emu, shadPS4 and their contributors. Kamen Rider © Ishimori Production Inc. / Toei Company, Ltd.; the game © BANDAI NAMCO Entertainment Inc. Not affiliated with or endorsed by Ishimori Production, Toei, BANDAI NAMCO Entertainment or Sony Interactive Entertainment.
