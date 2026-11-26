# WebView changelog

How each Android System WebView build behaves on our players. Add a row when a build is added or tested, and
update its behaviour as test results come in. Results are dated; counts are devices, not reports.

## Before a build goes to `alpha` or `stable`

- Test it with Crunch Fitness designs and with Canva templates; 105 broke both.
- Until a build has passed those tests, put it only on devices whose stations play images, videos and
  templates that do not use Canva.

## Platforms

| Device | Android | Apps it runs | Notes |
| ------ | ------- | ------------ | ----- |
| X4 (Ugoos) | 11 (SDK 30) | 32-bit only (`ro.product.cpu.abilist` = `armeabi-v7a,armeabi`) | Every WebView runs its 32-bit code here, so a build that also contains 64-bit code behaves like the 32-bit build of the same version. |
| X3 | 9 (SDK 28) | 32-bit only (`armeabi-v7a,armeabi`) | Builds that need Android 10+ (`minAPI29`) do not install. |

The player app (`com.androidjs.androidplayer`) is 32-bit. Builds that APKMirror labels `maxAPI28` install and run on the
X4. Trichrome builds (a WebView APK that "requires a library: Trichrome Library") need a second APK installed first;
the launcher installs only one APK, so they cannot be deployed through a channel.

## Hosted builds

| Version | Build code | Code | Min Android | Channels | Behaviour on our players (as of 2026-11-25) |
| ------- | ---------- | ---- | ----------- | -------- | ------------------------------------------- |
| 150.0.7871.181 | 787118103 | 64 + 32-bit | 10 | `superalpha-x4` | X4 only (does not install on X3). One X4 stalled about 24 h after boot. Three X4 test devices on it since 2026-11-25 15:04 PST. |
| 138.0.7204.181 | 720418100 | 32-bit | 8 | `alpha`, `superalpha` | X4: video stalls (5 of 6 X4s stalled in logs to 2026-11-23). |
| 138.0.7204.45 | 720404510 | 32-bit | 8 | `stable`, `None` | X4: video stalls (27% of 3,253 active X4s stalled in logs to 2026-11-23). X3s on the same stations: 0 of 25 stalling. |
| 120.0.6099.210 | | 32-bit | | `canva` | X4: 4 of 22 stalled in logs to 2026-11-23. |
| 105.0.5195.136 | 519513600 | 32-bit | 6 | `version` | Breaks the Crunch Fitness design and leaks memory with Canva templates (exact effects not recorded). X4: 0 of 11 stalled, 0 of 5 with video. Do not deploy. |

"Video stalls" means a device reaches a state where every video freezes after a few frames until the player app
restarts; see DTS-392.

## Tested, not hosted

Downloaded from APKMirror on 2026-11-25. Each installed with `adb install -r -d` on an X4 (StevenTV X4 UpRight,
6097) and played video after the player restarted. Not yet tested for stalls, Crunch Fitness designs or Canva.

| Version | Build code | Code | Min Android | Size (bytes) | MD5 |
| ------- | ---------- | ---- | ----------- | ------------ | --- |
| 159.0.8154.33 | 815403310 | 32-bit | 10 | 98,923,612 | `de7108c3abfaafd4fd71c19a0972ce59` |
| 155.0.8059.46 | 805904603 | 64 + 32-bit | 10 | 259,974,001 | `24b56dd0af321c2311d90c3d10f4cc8b` |
| 152.0.7977.88 | 797708800 | 32-bit | 10 | 96,010,687 | `2b2bd1aaa4797054731caef7bc575082` |
| 152.0.7977.88 | 797708803 | 64 + 32-bit | 10 | 265,306,941 | `3164828b2a478db4b0df9e24bcc63c8d` |
| 138.0.7204.45 | 720404501 | 64 + 32-bit | 8 | 222,304,918 | SHA-256 `ef6bdeb7ece789eda7305eeda482b5c57b0727fa4a55c1877a76e78a9c544c5b` |

155 has no 32-bit-only build for Android 10 or 11 (its 32-bit build needs Android 12L), so it ships as the larger file.

## Adding a build

1. Upload the APK to the `android-system-webview-apk` S3 bucket (us-west-2).
2. Add a channel file here with `revision` (the version name), `apk_file` (the S3 URL) and `hash` (the APK's MD5,
   which the launcher checks after downloading).
3. Set the device's `WebviewChannel` to the file's name without `.json`. The tracking device page offers only
   Stable, Alpha and Canva, so other channels are set in the database.
4. The launcher reads the channel at check-in but installs a new WebView only when the launcher starts, so reboot
   the device. Its next check-in reports `webview_version`.
5. Add the build to this changelog.
