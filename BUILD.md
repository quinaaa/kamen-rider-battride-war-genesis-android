# Building the APK

Linux (tested on Nobara / Fedora), about 30 GB free, internet for the first run.

1. Clone zFitness/gow3_android at the commit in SOURCES.md (with submodules) as `dmc_android/` next to these
   scripts and apply the changes (the launcher's pictures are left out, this port draws its own):
   `git -C dmc_android apply --exclude='*.webp' --exclude='*.jpeg' ../patches/dmc_android.diff`.
2. Clone B4S-Android at the commit in SOURCES.md as `B4S-Android/` next to these scripts.
3. Build: `DW8_VERSION=0.1.1 bash kr_android_apk.sh` (first run: Android SDK/NDK, FFmpeg and FEX take a while).
   Output: `Kamen-Rider-Battride-War-Genesis-v0.1.1.apk`.

The APK holds no game code and no game artwork. On the phone, pick your own dump of CUSA02716 with update 01.02 (folder or .pkg).
