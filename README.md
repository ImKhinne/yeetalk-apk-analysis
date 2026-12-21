# Yeetalk APK Analysis (`com.imback.yeetalk` 2.60.0)

Analisis reverse engineering statis terhadap paket split APK
`Yeetalk_2.60.0.apks` (base + `arm64_v8a` + `xxhdpi`) milik pemilik perangkat.

## Ringkasan Hasil

| Item | Hasil |
|---|---|
| Package | `com.imback.yeetalk` |
| Versi | `2.60.0` (versionCode 1982) |
| minSdk / targetSdk | 27 / 36 |
| Arsitektur utama | Flutter (Dart AOT `libapp.so`) + host Java `com.imback.palpal.*` |
| Komponen manifest | 257 (16 exported) |
| Permission | 42 |
| URL unik | 634 |
| Host valid | 209 |
| Native lib | 41 `.so` (`arm64-v8a`, ~112 MB) |
| Proto | 14 (bawaan Firebase/Crashlytics) |
| Java hasil jadx | 35.554 file |

### Temuan Keamanan Utama

- Cleartext traffic diizinkan: `usesCleartextTraffic=true`,
  `res/xml/jz_network_security_config.xml` (base-config), serta domain
  `tcdn.palpalapp.com`, `h5.meetu.ltd`, dan IP `13.214.114.99`.
- 16 komponen exported, termasuk deep link `yeetalk://splash`,
  `yeetalk://transit`, `palpal01190892://palpal.com/user/realname`.
- Endpoint test/gray ikut ter-bundle: `test-api.palpalapp.com`,
  `appapi-gray.palpalapp.com`, `test-h5.palpalapp.com`, `h5-gray.palpalapp.com`.
- SDK/fitur: Tencent IM, Tencent LiteAV/TRTC, Agora RTC, Zego, Firebase
  (FCM/Crashlytics/Performance), Bugly, MMKV, ML Kit Language ID, Meta Audience
  Network, Mintegral, Pangle, UMeng, Alipay, WeChat.
- Enkripsi body request/response di Dart: `EncryptResponseInterceptor`,
  `aesEncryptReqDody`, `AesHeader`, `pointycastle`.
- Nilai sensitif diredaksi di laporan; integritas diverifikasi lewat SHA-256.

## Struktur Repository

```text
yeetalk-apk-analysis/
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   ├── ARCHITECTURE.md
│   ├── FEATURES.md
│   └── SECURITY_NOTES.md
├── scripts/
│   ├── analyze_apk.py
│   └── requirements.txt
├── reports/
│   ├── LAPORAN_REVERSE_ENGINEERING.md
│   ├── manifest_summary.json
│   ├── endpoints.json
│   ├── secrets_redacted.json
│   ├── features.md
│   ├── libs_native.txt
│   └── analysis_raw.json
└── work/
    └── .gitkeep
```

## Alat yang Digunakan

- `openjdk-17` / `openjdk-21` (Termux `pkg`)
- `apktool` 3.0.3
- `jadx` 1.5.7
- `aapt` / `aapt2` 16.0.0.4
- Python 3.14 + stdlib (`pyaxmlparser`, `androguard`, `requests`, `protobuf`,
  `cryptography` terpasang untuk verifikasi tambahan)

## Reproduksi

```bash
cd ~/yeetalk-apk-analysis
mkdir -p work/extracted work/libs
unzip -o "/storage/emulated/0/Project ngasal/Yeetalk_2.60.0.apks" -d work/extracted
apktool d -f work/extracted/base.apk -o work/apktool_out
unzip -o work/extracted/base.apk 'classes*.dex' -d work/dex
unzip -o work/extracted/split_config.arm64_v8a.apk 'lib/*' -d work/libs
for d in work/dex/classes*.dex; do
  n=$(basename "$d" .dex)
  jadx --no-res -j 2 -d "work/jadx_out/$n" "$d"
done
python3 scripts/analyze_apk.py
```

`analyze_apk.py` hanya memakai standard library Python dan membaca hasil
`work/apktool_out`, `work/dex`, `work/libs`, dan `work/jadx_out`.

## Laporan Utama

- [reports/LAPORAN_REVERSE_ENGINEERING.md](reports/LAPORAN_REVERSE_ENGINEERING.md)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/SECURITY_NOTES.md](docs/SECURITY_NOTES.md)

## Batasan

- Analisis 100% statis; tidak ada traffic capture, instrumentasi dinamis,
  pengujian endpoint, atau probing aturan Firebase.
- Logika bisnis utama berada di Dart AOT (`libapp.so`) sehingga path API,
  header kustom, dan derivasi kunci tidak terbaca sebagai teks Java.
- `jadx` melaporkan sebagian error decompile; kode yang gagal didekompilasi
  tetap tersedia sebagai smali di `work/apktool_out/`.
