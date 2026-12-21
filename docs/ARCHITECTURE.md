# Arsitektur Aplikasi

## Lapisan

1. **Host Android (Java/Kotlin)** — `com.imback.palpal.App`,
   `com.imback.palpal.splash.SplashActivity`, `FlutterTranslateContainerActivity`,
   `TransitActivity`, `WXEntryActivity`, `BindAlipayAccountActivity`,
   `PayResultActivity`. Mengelola lifecycle, deep link, pembayaran, dan plugin
   Flutter.
2. **Flutter UI + Dart AOT** — `libflutter.so` + `libapp.so`. Modul utama:
   `generated/assets.dart`, `generated/intl`, `generated/json`, `generated/l10n.dart`, `main.dart`, `model`, `page/decorate`, `page/gift_wall`, `page/love_manor`, `page/manor`, `page/pet`, `page/relation`, `page/room`, `page/user`, `page/web`, `page/webview_container_page.dart`, `router_map.dart`.
3. **Jembatan native/SDK** — Tencent IM (`libImSDK.so`), Tencent LiteAV/TRTC,
   Agora RTC, Zego, ML Kit language ID, Bugly, MMKV, Firebase, Crashlytics,
   protobuf, Meta Audience Network, Mintegral, Pangle, UMeng, Alipay, WeChat.
4. **Jaringan** — `Dio` di Dart dengan `EncryptResponseInterceptor` dan
   `aesEncryptReqDody`; host API `appapi.palpalapp.com` (+ varian gray/test),
   H5 `h5.palpalapp.com`, CDN `cdn.palpalapp.com` / `tcdn.palpalapp.com`, OSS
   `palpal.oss-cn-hangzhou.aliyuncs.com`, Realtime DB
   `palpal-db088.firebaseio.com`, FCM, dan signaling/IM/RTC SDK.
5. **Penyimpanan lokal** — MMKV, DataStore, file cache aplikasi.

## Alur Data

- UI Flutter → service Dart → Dio interceptor (enkripsi body AES) → API
  first-party → respons didekripsi oleh interceptor.
- Chat/kehadiran realtime → Tencent IM (`libImSDK.so`), voice/video →
  Agora/Zego/LiteAV.
- Push → FCM (`FirebaseInstanceIdReceiver`), crash → Crashlytics/Bugly.
- Pembayaran/penarikan → H5 `h5.palpalapp.com` dan SDK Alipay/WeChat.

## Paket Java Terbesar

| Paket | Jumlah smali |
|---|---|
| `com/google/android` | 4788 |
| `com/mbridge/msdk` | 3661 |
| `com/bytedance/sdk` | 3354 |
| `com/google/common` | 1925 |
| `com/imback/chat` | 1149 |
| `com/tencent/thumbplayer` | 885 |
| `com/imback/room` | 822 |
| `com/google/crypto` | 794 |
| `com/tencent/imsdk` | 755 |
| `com/tencent/ugc` | 748 |
| `com/imback/user` | 746 |
| `com/vungle/ads` | 716 |
| `com/tencent/liteav` | 638 |
| `com/bytedance/adsdk` | 635 |
| `org/chromium/net` | 567 |
| `com/imback/commonbase` | 555 |
| `androidx/datastore/preferences` | 540 |
| `com/google/firebase` | 513 |
| `org/xbill/DNS` | 489 |
| `io/agora/rtc2` | 437 |

## Aset Native

41 library `arm64-v8a`; lihat `reports/libs_native.txt`.
