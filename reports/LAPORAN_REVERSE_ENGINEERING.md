# Laporan Reverse Engineering — Yeetalk (`com.imback.yeetalk`)

Dibuat: 2026-12-21T06:16:28+00:00  
APK sumber: `Yeetalk_2.60.0.apks` (base.apk + split `arm64_v8a` + `xxhdpi`)

## 1. Ringkasan Eksekutif

| Atribut | Nilai |
|---|---|
| Package | `com.imback.yeetalk` |
| Versi | `2.60.0` (versionCode `1982`) |
| minSdk / targetSdk / compileSdk | `27` / `36` / `36` |
| Application class | `com.imback.palpal.App` |
| Launcher activity | `com.imback.palpal.splash.SplashActivity` |
| Komponen manifest | 257 (exported: 16) |
| Permission | 42 |
| URL unik | 634 |
| Host unik (valid) | 209 |
| Native library | 41 `.so` (111,955,800 byte) |
| Proto files | 14 |
| Aktivitas / Fragment | 202 / 91 |
| allowBackup / debuggable | `false` / `false` |
| usesCleartextTraffic | `true` |

Aplikasi adalah **Flutter** (`libflutter.so`, `libapp.so` Dart AOT) dengan host
Java/Kotlin tipis (`com.imback.palpal.*`) yang menjembatani SDK native: Tencent
IM/LiteAV, Agora, Zego, Firebase (FCM/Crashlytics/Performance), Bugly, MMKV,
Meta Audience Network, Mintegral, Pangle, UMeng, dan Alipay/WeChat.

## 2. Manifest & Permission

Permission (42):

- `android.permission.ACCESS_ADSERVICES_AD_ID`
- `android.permission.ACCESS_ADSERVICES_ATTRIBUTION`
- `android.permission.ACCESS_ADSERVICES_CUSTOM_AUDIENCE`
- `android.permission.ACCESS_ADSERVICES_TOPICS`
- `android.permission.ACCESS_COARSE_LOCATION`
- `android.permission.ACCESS_FINE_LOCATION`
- `android.permission.ACCESS_NETWORK_STATE`
- `android.permission.ACCESS_WIFI_STATE`
- `android.permission.BLUETOOTH`
- `android.permission.BLUETOOTH_CONNECT`
- `android.permission.CAMERA`
- `android.permission.CHANGE_NETWORK_STATE`
- `android.permission.DOWNLOAD_WITHOUT_NOTIFICATION`
- `android.permission.FOREGROUND_SERVICE`
- `android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK`
- `android.permission.FOREGROUND_SERVICE_MEDIA_PROJECTION`
- `android.permission.FOREGROUND_SERVICE_MICROPHONE`
- `android.permission.INTERNET`
- `android.permission.MODIFY_AUDIO_SETTINGS`
- `android.permission.POST_NOTIFICATIONS`
- `android.permission.READ_BASIC_PHONE_STATE`
- `android.permission.READ_EXTERNAL_STORAGE`
- `android.permission.READ_MEDIA_AUDIO`
- `android.permission.READ_MEDIA_IMAGES`
- `android.permission.READ_MEDIA_VIDEO`
- `android.permission.READ_MEDIA_VISUAL_USER_SELECTED`
- `android.permission.RECORD_AUDIO`
- `android.permission.SYSTEM_ALERT_WINDOW`
- `android.permission.VIBRATE`
- `android.permission.WAKE_LOCK`
- `android.permission.WRITE_EXTERNAL_STORAGE`
- `com.amazon.privacypass.ATTEST`
- `com.android.launcher.permission.INSTALL_SHORTCUT`
- `com.android.launcher.permission.READ_SETTINGS`
- `com.android.launcher.permission.UNINSTALL_SHORTCUT`
- `com.android.launcher.permission.WRITE_SETTINGS`
- `com.android.vending.BILLING`
- `com.google.android.c2dm.permission.RECEIVE`
- `com.google.android.finsky.permission.BIND_GET_INSTALL_REFERRER_SERVICE`
- `com.google.android.gms.permission.AD_ID`
- `com.imback.yeetalk.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`
- `com.oplus.ocs.permission.third`

Komponen exported (16):

| Tipe | Nama | Permission | Authority | Actions | Scheme/Host |
|---|---|---|---|---|---|
| activity | `com.imback.palpal.splash.SplashActivity` | - | - | android.intent.action.MAIN, android.intent.action.VIEW | - |
| activity | `com.imback.palpal.wxapi.WXEntryActivity` | - | - | - | - |
| activity | `com.imback.palpal.transit.TransitActivity` | - | - | android.intent.action.VIEW | - |
| activity | `com.imback.palpal.wxapi.WXPayEntryActivity` | - | - | - | - |
| activity | `com.imback.wallet.bind.BindAlipayAccountActivity` | - | - | android.intent.action.VIEW | - |
| activity | `com.facebook.CustomTabActivity` | - | - | android.intent.action.VIEW | - |
| provider | `com.facebook.FacebookContentProvider` | - | com.facebook.app.FacebookContentProvider2548104742137659 | - | - |
| activity | `com.imback.flutter_container.FlutterTranslateContainerActivity` | - | - | - | - |
| receiver | `com.google.firebase.iid.FirebaseInstanceIdReceiver` | com.google.android.c2dm.permission.SEND | - | com.google.android.c2dm.intent.RECEIVE | - |
| service | `com.google.android.gms.auth.api.signin.RevocationBoundService` | com.google.android.gms.auth.api.signin.permission.REVOCATION_NOTIFICATION | - | - | - |
| service | `androidx.work.impl.background.systemjob.SystemJobService` | android.permission.BIND_JOB_SERVICE | - | - | - |
| receiver | `androidx.work.impl.diagnostics.DiagnosticsReceiver` | android.permission.DUMP | - | androidx.work.diagnostics.REQUEST_DIAGNOSTICS | - |
| receiver | `androidx.profileinstaller.ProfileInstallReceiver` | android.permission.DUMP | - | androidx.profileinstaller.action.BENCHMARK_OPERATION, androidx.profileinstaller.action.INSTALL_PROFILE, androidx.profileinstaller.action.SAVE_PROFILE, androidx.profileinstaller.action.SKIP_FILE | - |
| activity | `com.alipay.sdk.app.PayResultActivity` | - | - | - | - |
| activity | `com.alipay.sdk.app.AlipayResultActivity` | - | - | - | - |
| receiver | `com.mbridge.msdk.foundation.same.broadcast.NetWorkChangeReceiver` | - | - | android.net.conn.CONNECTIVITY_CHANGE | - |

Catatan: `SplashActivity` adalah launcher sekaligus deep link
`yeetalk://splash`; `TransitActivity` menangani `yeetalk://transit`;
`BindAlipayAccountActivity` menangani skema kustom `palpal01190892://palpal.com/user/realname`
tanpa permission pembatas.

## 3. Network Security Config

- `res/xml/jz_network_security_config.xml` — base-config cleartext: `true`
- `res/xml/network_security_config.xml` — base-config cleartext: `None`
  - domain `tcdn.palpalapp.com` includeSubdomains=`true` cleartext='true'
  - domain `h5.meetu.ltd` includeSubdomains=`true` cleartext='true'
  - domain `13.214.114.99` includeSubdomains=`true` cleartext='true'

Manifest juga menetapkan `android:usesCleartextTraffic="true"`.

## 4. Endpoint & Network

### 4.1 Host aplikasi (first-party)

| Host | Kemunculan | Grup |
|---|---|---|
| `test-api.palpalapp.com` | 2 | app-api |
| `appapi-gray.palpalapp.com` | 2 | app-api |
| `appapi.palpalapp.com` | 2 | app-api |
| `h5.palpalapp.com` | 48 | app-h5 |
| `test-h5.palpalapp.com` | 11 | app-h5 |
| `h5-gray.palpalapp.com` | 10 | app-h5 |
| `palpal.oss-cn-hangzhou.aliyuncs.com` | 57 | app-cdn-oss |
| `cdn.palpalapp.com` | 17 | app-cdn-oss |
| `tcdn.palpalapp.com` | 2 | app-cdn-oss |

### 4.2 Endpoint API terlihat (URL bersih)

- `https://appapi-gray.palpalapp.com/`
- `https://appapi.palpalapp.com/`
- `https://test-api.palpalapp.com/`

### 4.3 Halaman H5 first-party

- `https://h5-gray.palpalapp.com`
- `https://h5.palpalapp.com`
- `https://h5.palpalapp.com/actionStandard`
- `https://h5.palpalapp.com/agreement`
- `https://h5.palpalapp.com/alipayAutoRecharge/index.html`
- `https://h5.palpalapp.com/alipayAutoRecharge/index.html?show_btn=`
- `https://h5.palpalapp.com/antiFraud/index.html`
- `https://h5.palpalapp.com/appExplain?name=nobleUpgrade`
- `https://h5.palpalapp.com/blockWebTip`
- `https://h5.palpalapp.com/callHistory`
- `https://h5.palpalapp.com/cardPurchase`
- `https://h5.palpalapp.com/closeValueTasks`
- `https://h5.palpalapp.com/complaintsReport`
- `https://h5.palpalapp.com/familyActiveRecord`
- `https://h5.palpalapp.com/familyApplyList`
- `https://h5.palpalapp.com/familyInfo/#/`
- `https://h5.palpalapp.com/familyInfo/#/?loc=hall`
- `https://h5.palpalapp.com/familyInfo/#/edit-image?edit=avatar`
- `https://h5.palpalapp.com/familyInfo/#/edit-text?edit=name`
- `https://h5.palpalapp.com/familyInfo/#/family-member`
- `https://h5.palpalapp.com/familyInfo/#/info-edit`
- `https://h5.palpalapp.com/familyMedal`
- `https://h5.palpalapp.com/mysteriousPurchase`
- `https://h5.palpalapp.com/notice/index.html`
- `https://h5.palpalapp.com/pkResultAward`
- `https://h5.palpalapp.com/privacy`
- `https://h5.palpalapp.com/privacy?type=external_collect_data_desc`
- `https://h5.palpalapp.com/privacy?type=self_collect_data_desc`
- `https://h5.palpalapp.com/protocols/#/automaticRenewal`
- `https://h5.palpalapp.com/protocols/#/mysteriousBehavior`
- `https://h5.palpalapp.com/protocols/#/recharge`
- `https://h5.palpalapp.com/protocols/#/subscriptionService`
- `https://h5.palpalapp.com/quickMatchStandard`
- `https://h5.palpalapp.com/ranking/index.html`
- `https://h5.palpalapp.com/relationBuildPop`
- `https://h5.palpalapp.com/relationDetail`
- `https://h5.palpalapp.com/relationshipInvitation`
- `https://h5.palpalapp.com/tradeRecord/index.html`
- `https://h5.palpalapp.com/vipIntroduction`
- `https://h5.palpalapp.com/withdraw/index.html`

### 4.4 CDN / OSS first-party

- `http://tcdn.palpalapp.com`
- `https://cdn.palpalapp.com`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/%E4%B9%8C%E6%8B%89%E5%9C%AD.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/%E5%B7%B4%E6%8B%BF%E9%A9%AC.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/%E6%B3%A2%E5%A4%9A%E9%BB%8E%E5%90%84.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/%E7%A7%91%E5%A8%81%E7%89%B9.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/%E8%92%99%E5%8F%A4.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Argentina.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Australia.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Austria.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Belarus.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Belgium.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Bengal.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Brazil.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Cambodia.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Canada.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Chile.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Colombia.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Denmark.png`
- `https://palpal.oss-cn-hangzhou.aliyuncs.com/country/Ecuador.png`

### 4.5 Host pihak ketiga signifikan (60 teratas dari 209 host)

| Host | Kemunculan | Grup |
|---|---|---|
| `palpal.oss-cn-hangzhou.aliyuncs.com` | 57 | app-cdn-oss |
| `h5.palpalapp.com` | 48 | app-h5 |
| `cdn.palpalapp.com` | 17 | app-cdn-oss |
| `www.webrtc.org` | 16 | third-party |
| `www.googleapis.com` | 13 | third-party |
| `test-h5.palpalapp.com` | 11 | app-h5 |
| `www.slf4j.org` | 11 | third-party |
| `127.0.0.1` | 11 | local |
| `h5-gray.palpalapp.com` | 10 | app-h5 |
| `github.com` | 9 | third-party |
| `googleads.g.doubleclick.net` | 8 | ads-analytics |
| `mclient.alipay.com` | 8 | alipay |
| `issuetracker.google.com` | 7 | third-party |
| `developers.facebook.com` | 7 | third-party |
| `www.verisign.com` | 7 | third-party |
| `www.geotrust.com` | 7 | third-party |
| `local.com` | 6 | third-party |
| `pagead2.googlesyndication.com` | 6 | ads-analytics |
| `play.google.com` | 5 | third-party |
| `developers.google.com` | 5 | third-party |
| `www.google.com` | 5 | third-party |
| `www.startssl.com` | 5 | third-party |
| `ns.adobe.com` | 4 | third-party |
| `developer.android.com` | 4 | third-party |
| `whatwg.org` | 4 | third-party |
| `developer.umeng.com` | 4 | ads-analytics |
| `cloud.tencent.com` | 4 | third-party |
| `crl.thawte.com` | 4 | third-party |
| `www.symauth.com` | 4 | third-party |
| `crl.geotrust.com` | 4 | third-party |
| `mediation.goog` | 3 | third-party |
| `lf-static.tiktokpangle-cdn-us.com` | 3 | ads-analytics |
| `wappaygw.alipay.com` | 3 | alipay |
| `crbug.com` | 3 | third-party |
| `firebase.google.com` | 3 | firebase |
| `cnlogs.umeng.com` | 3 | ads-analytics |
| `android.googlesource.com` | 3 | third-party |
| `curl.se` | 3 | third-party |
| `ocsp.godaddy.com` | 3 | third-party |
| `crl.godaddy.com` | 3 | third-party |
| `www.thawte.com` | 3 | third-party |
| `cybertrust.omniroot.com` | 3 | third-party |
| `commercial.kugou.com` | 3 | third-party |
| `crl.verisign.com` | 3 | third-party |
| `logo.verisign.com` | 3 | third-party |
| `crl.entrust.net` | 3 | third-party |
| `www.digicert.com` | 3 | third-party |
| `cloud.google.com` | 2 | third-party |
| `developer.mozilla.org` | 2 | third-party |
| `www.ietf.org` | 2 | third-party |
| `tizen.org` | 2 | third-party |
| `www.googletagservices.com` | 2 | third-party |
| `pubads.g.doubleclick.net` | 2 | ads-analytics |
| `render.alipay.hk` | 2 | alipay |
| `mclient.alipay.hk` | 2 | alipay |
| `facebook.com` | 2 | third-party |
| `exoplayer.dev` | 2 | third-party |
| `app-measurement.com` | 2 | ads-analytics |
| `tcdn.palpalapp.com` | 2 | app-cdn-oss |
| `test-api.palpalapp.com` | 2 | app-api |

Daftar host lengkap ada di `endpoints.json`; URL mentah lengkap (termasuk hasil
ekstraksi biner Dart yang mengandung sisa gabungan string) tersimpan di field
`urls`.

### 4.6 Retrofit / OkHttp / gRPC

- Anotasi Retrofit ditemukan: 0 endpoint,
  0 header.
- Base URL literal: 2.
- Logika request utama berada di Dart AOT (`Dio`), bukan Retrofit Java; path API
  dan interceptor tidak terbaca sebagai teks Java.
- Indikator lapisan jaringan Dart: EncryptResponseInterceptor, aesEncryptReqDody, AesHeader, pointycastle, dio, protobuf.

## 5. Hardcoded Secrets & Config

### 5.1 Firebase config (`res/values/strings.xml`)

- `default_web_client_id` = `727936669118-0l5f54qva6bengii3f985iljbsrc3jbp.apps.googleusercontent.com`
- `firebase_database_url` = `https://palpal-db088.firebaseio.com`
- `gcm_defaultSenderId` = `727936669118`
- `google_api_key` = `AIzaSyA4nKSdMjCQubF94Css-gwtTnETr7EXT8c`
- `google_app_id` = `1:727936669118:android:3537a463cb597cb11495ef`
- `google_crash_reporting_api_key` = `AIzaSyA4nKSdMjCQubF94Css-gwtTnETr7EXT8c`
- `google_storage_bucket` = `palpal-db088.appspot.com`
- `project_id` = `palpal-db088`

### 5.2 Identifier SDK publik (client-side, bukan secret server)

- `default_web_client_id` = `7279....com` (sha256 `e54abeaa834f…`, 72 char, public_client_identifier)
- `facebook_app_id` = `2548...7659` (sha256 `c637e5bd6a56…`, 16 char, public_client_identifier)
- `facebook_app_token` = `0cb0...d230` (sha256 `4ad2f2318656…`, 32 char, public_client_identifier)
- `firebase_database_url` = `http....com` (sha256 `811bf4484a98…`, 35 char, public_client_identifier)
- `gcm_defaultSenderId` = `7279...9118` (sha256 `6f3bcfae3a03…`, 12 char, public_client_identifier)
- `google_api_key` = `AIza...XT8c` (sha256 `9f72949fe326…`, 39 char, public_client_identifier)
- `google_app_id` = `1:72...95ef` (sha256 `4608d553e690…`, 45 char, public_client_identifier)
- `google_crash_reporting_api_key` = `AIza...XT8c` (sha256 `9f72949fe326…`, 39 char, public_client_identifier)
- `google_storage_bucket` = `palp....com` (sha256 `c8a629b51ad4…`, 24 char, public_client_identifier)
- `project_id` = `palp...b088` (sha256 `43c1988f15fc…`, 12 char, public_client_identifier)
- `com.google.android.gms.ads.APPLICATION_ID` = `ca-a...7453` (sha256 `e7ab92c4dfb4…`, 38 char, public_client_identifier)

### 5.3 Temuan pola sensitif (diredaksi)

| # | Tipe | Nama | Nilai (redacted) | Panjang | Klasifikasi | Sumber |
|---|---|---|---|---|---|---|
| 1 | google_api_key | `google_api_key` | `AIza...XT8c` | 39 | public_sdk_key_likely | `res/values/strings.xml` |
| 2 | named_secret | `AppKey` | `0DOU...LYU3` | 16 | public_sdk_key_likely | `dex/classes8.dex` |

Tidak ditemukan blok private key, AWS access key, atau JWT hardcoded pada
pemindaian pola. `mainAppKey` PAG SDK (`AppKey`) dan `google_api_key` adalah
identifier klien yang memang tertanam di APK; risiko penyalahgunaan bergantung
pada pembatasan di konsol penyedia.

## 6. Fitur & Struktur Aplikasi

Bottom navigation (dari aset Lottie): chat, match, mine, moment, room.

Modul Dart (`package:yeetalk_flutter/...`) terbanyak:

| Modul | Jumlah file |
|---|---|
| `page/manor` | 144 |
| `model` | 123 |
| `page/room` | 120 |
| `page/pet` | 64 |
| `page/decorate` | 32 |
| `page/relation` | 32 |
| `page/love_manor` | 28 |
| `common/widget` | 25 |
| `page/gift_wall` | 21 |
| `common/type` | 15 |
| `generated/intl` | 10 |
| `common/utils` | 8 |
| `common/svga_player` | 5 |
| `common/base` | 4 |
| `common/native` | 4 |
| `common/helper` | 3 |
| `common/net` | 3 |
| `page/user` | 3 |
| `common/styles` | 1 |
| `generated/l10n.dart` | 1 |
| `generated/assets.dart` | 1 |
| `main.dart` | 1 |
| `router_map.dart` | 1 |
| `common/state` | 1 |
| `common/router` | 1 |
| `common/constant` | 1 |
| `generated/json` | 1 |
| `page/web` | 1 |
| `common/dao` | 1 |
| `page/webview_container_page.dart` | 1 |

- 91 fragment Java terdeteksi: lihat `features.md`.
- Library terdeteksi: Agora RTC, Alipay SDK, Dart AOT (Flutter app), Firebase, Firebase Crashlytics, Flutter, Flutter engine, ML Kit, ML Kit Language ID, Meta Audience Network, Protobuf, Tencent Bugly, Tencent IM SDK, Tencent LiteAV/TRTC, Tencent MMKV, Zego RTC.
- Indikator kriptografi/jaringan Dart: EncryptResponseInterceptor, aesEncryptReqDody, AesHeader, pointycastle, dio, protobuf.

## 7. Native Libraries (`arm64-v8a`)

Total 41 library, 111,955,800 byte. Daftar lengkap di
`libs_native.txt`.

| Library | Ukuran (byte) |
|---|---|
| `libBugly.so` | 190,656 |
| `libBugly_Native.so` | 195,200 |
| `libImSDK.so` | 4,023,424 |
| `libZegoConnection.so` | 4,231,344 |
| `libagora-fdkaac.so` | 723,256 |
| `libagora-ffmpeg.so` | 6,235,896 |
| `libagora-rtc-sdk.so` | 31,229,264 |
| `libagora-soundtouch.so` | 198,496 |
| `libagora_audio_beauty_extension.so` | 2,109,024 |
| `libagora_clear_vision_extension.so` | 4,417,696 |
| `libagora_screen_capture_extension.so` | 411,712 |
| `libalinetworkdiagnosis.so` | 100,520 |
| `libaosl.so` | 561,176 |
| `libapminsighta.so` | 102,256 |
| `libapminsightb.so` | 124,352 |
| `libapp.so` | 12,911,520 |
| `libbuffer_pgl.so` | 9,000 |
| `libcrashlytics-common.so` | 864,920 |
| `libcrashlytics-handler.so` | 222,248 |
| `libcrashlytics-trampoline.so` | 4,928 |
| `libcrashlytics.so` | 232,152 |
| `libdatastore_shared_counter.so` | 7,112 |
| `libffavc.so` | 1,161,456 |
| `libfile_lock_pgl.so` | 6,312 |
| `libflutter.so` | 10,714,752 |
| `libglog.so` | 959,536 |
| `liblanguage_id_l2c_jni.so` | 1,035,408 |
| `libliteavsdk.so` | 15,310,056 |
| `libmmkv.so` | 589,272 |
| `libnms.so` | 342,232 |
| `libpag.so` | 3,370,784 |
| `libpglarmor.so` | 68,776 |
| `libsls_producer.so` | 175,504 |
| `libtcpcore-master.so` | 2,528,016 |
| `libtcpdownloadproxy.so` | 2,613,176 |
| `libtcpthirdparties-master.so` | 329,808 |
| `libtt_ugen_layout.so` | 440,672 |
| `libtxffmpeg.so` | 2,606,608 |
| `libtxsoundtouch.so` | 194,344 |
| `libumeng-spy.so` | 398,472 |
| `libyeetalk-core.so` | 4,464 |

## 8. Protobuf & Assets

Proto files (14):

- `unknown/Log.proto` (374 B)
- `unknown/client_analytics.proto` (2,982 B)
- `unknown/google/protobuf/any.proto` (6,154 B)
- `unknown/google/protobuf/api.proto` (7,728 B)
- `unknown/google/protobuf/duration.proto` (4,892 B)
- `unknown/google/protobuf/empty.proto` (2,363 B)
- `unknown/google/protobuf/field_mask.proto` (8,185 B)
- `unknown/google/protobuf/source_context.proto` (2,341 B)
- `unknown/google/protobuf/struct.proto` (3,778 B)
- `unknown/google/protobuf/timestamp.proto` (6,449 B)
- `unknown/google/protobuf/type.proto` (6,367 B)
- `unknown/google/protobuf/wrappers.proto` (4,044 B)
- `unknown/messaging_event.proto` (2,381 B)
- `unknown/messaging_event_extension.proto` (883 B)

Semua proto berasal dari paket `unknown/` bawaan SDK (Firebase/Crashlytics),
bukan skema API aplikasi.

Ekstensi aset: `.webp`=1067, `.png`=837, `.json`=58, `.svga`=53, `.pag`=22, `.xml`=15, `.jpg`=10, `.ttf`=9, `.mp3`=5, `<none>`=2, `.zip`=1, `.mp4`=1. File konfigurasi di `assets/`:

- `assets/countries.json` (9,731 B)
- `assets/family_guide.json` (1,054 B)
- `assets/lav_call_speaking.json` (9,088 B)
- `assets/lav_contacts_empty.json` (196,158 B)
- `assets/lav_conv_list_room_active.json` (16,765 B)
- `assets/lav_empty_like.json` (177,049 B)
- `assets/lav_fans_empty.json` (225,575 B)
- `assets/lav_follow_empty.json` (281,135 B)
- `assets/lav_home_tab_chat.json` (14,016 B)
- `assets/lav_home_tab_chat_dark.json` (14,592 B)
- `assets/lav_home_tab_match.json` (11,440 B)
- `assets/lav_home_tab_match_dark.json` (11,806 B)
- `assets/lav_home_tab_mine.json` (13,039 B)
- `assets/lav_home_tab_mine_dark.json` (13,562 B)
- `assets/lav_home_tab_moment.json` (14,591 B)
- `assets/lav_home_tab_moment_dark.json` (15,110 B)
- `assets/lav_home_tab_room.json` (63,536 B)
- `assets/lav_home_tab_room_dark.json` (77,635 B)
- `assets/lav_homepage_room.json` (15,391 B)
- `assets/lav_interact_under_accept.json` (5,679 B)
- `assets/lav_loading.json` (81,837 B)
- `assets/lav_match_in_video_room_avatar.json` (20,937 B)
- `assets/lav_match_in_video_room_btn.json` (68,568 B)
- `assets/lav_moment_follow.json` (34,691 B)
- `assets/lav_moment_list_item_like.json` (8,682 B)
- `assets/lav_msg_loading.json` (16,932 B)
- `assets/lav_msg_room_opening_other.json` (25,222 B)
- `assets/lav_msg_room_opening_self.json` (25,503 B)
- `assets/lav_room_applying.json` (14,190 B)
- `assets/lav_room_home_load_more.json` (26,236 B)
- `assets/lav_room_speaking.json` (1,438 B)
- `assets/lav_room_video_speaking.json` (18,924 B)
- `assets/lav_room_vip_speaking.json` (6,355 B)
- `assets/lav_search_empty.json` (208,132 B)
- `assets/lav_sound_msg_recording.json` (4,998 B)
- `assets/lav_user_in_room.json` (4,707 B)
- `assets/lav_video_list_national_bg.json` (8,701 B)
- `assets/lav_video_room_list.json` (15,506 B)
- `assets/mbridge_download_dialog_view.xml` (25,224 B)
- `assets/noble_title_data.json` (1,677 B)
- `assets/noble_upgrade_data.json` (935 B)
- `assets/room_meteor_bg.json` (5,005 B)
- `assets/rv_binddatas.xml` (2,072 B)
- `assets/therouter/routeMap.json` (30,003 B)
- `assets/flutter_assets/AssetManifest.json` (250,984 B)
- `assets/flutter_assets/FontManifest.json` (300 B)
- `assets/template/metadata.json` (660 B)
- `assets/template/big201/Root_1.xml` (9,507 B)
- `assets/template/big201/Root_2.xml` (9,913 B)
- `assets/template/customWebview/Root_1.xml` (2,294 B)
- `assets/template/customWebview/Root_2.xml` (2,294 B)
- `assets/template/ec404/Root_1.xml` (16,238 B)
- `assets/template/ec404/Root_2.xml` (16,320 B)
- `assets/template/ec404/more_offer_item.xml` (1,129 B)
- `assets/template/ecPlayable/Root_1.xml` (7,858 B)
- `assets/template/ecPlayable/Root_2.xml` (7,858 B)
- `assets/template/video202/Root_1.xml` (17,210 B)
- `assets/template/video202/Root_2.xml` (17,778 B)
- `assets/template/video904/Root_1.xml` (17,577 B)
- `assets/template/video904/Root_2.xml` (17,575 B)
- `assets/flutter_assets/assets/lottie/lav_loading.json` (81,837 B)
- `assets/flutter_assets/assets/lottie/lav_manor_pet_start_travel_anim.json` (52,656 B)
- `assets/flutter_assets/assets/lottie/lav_moment_like.json` (117,888 B)
- `assets/flutter_assets/assets/lottie/lav_search_empty.json` (208,132 B)
- `assets/flutter_assets/assets/lottie/lav_space_lottery_bg.json` (703,496 B)
- `assets/flutter_assets/assets/lottie/lav_space_lottery_btn_fg.json` (347,965 B)
- `assets/flutter_assets/assets/lottie/lav_space_adventure_lottery_bg/data.json` (22,440 B)
- `assets/flutter_assets/assets/lottie/lav_space_adventure_lottery_start/data.json` (23,997 B)
- `assets/flutter_assets/assets/lottie/lav_space_enter_adventure_bg/data.json` (19,703 B)
- `assets/flutter_assets/assets/lottie/lav_space_enter_adventure_content/data.json` (47,762 B)
- `assets/flutter_assets/assets/lottie/lav_space_lottery_result_dialog_fg/data.json` (30,004 B)
- `assets/flutter_assets/assets/lottie/lav_space_normal_lottery_bg/data.json` (17,130 B)
- `assets/flutter_assets/assets/lottie/lav_space_normal_lottery_start/data.json` (77,449 B)

Aset penting lain: `assets/tflite_langid.tflite.jpg` (model ML Kit Language ID),
`assets/dic` (data kamus/terjemahan), `assets/countries.json`,
`assets/family_guide.json`, `assets/cloudGame.zip`, dan
`assets/audience_network/classes.dex` (DEX tambahan Meta Audience Network).

## 9. Catatan Keamanan (Statis)

1. **Cleartext traffic diizinkan** (`usesCleartextTraffic=true` dan
   `jz_network_security_config.xml` base-config cleartext=true; domain
   `tcdn.palpalapp.com`, `h5.meetu.ltd`, IP `13.214.114.99`). Risiko
   intersepsi/manipulasi pada jaringan tidak tepercaya.
2. **16 komponen exported**, termasuk deep link
   `yeetalk://`, `palpal01190892://`, dan `BindAlipayAccountActivity` tanpa
   permission. Validasi input/otorisasi pada handler perlu diaudit.
3. **Endpoint test/gray ikut ter-bundle**: `test-api.palpalapp.com`,
   `appapi-gray.palpalapp.com`, `test-h5.palpalapp.com`, `h5-gray.palpalapp.com`.
   Pastikan endpoint non-produksi tidak dapat diakses publik.
4. **Firebase Realtime Database** `palpal-db088.firebaseio.com` terdeteksi;
   aturan baca/tulis tidak dapat diverifikasi tanpa pengujian aktif.
5. **Enkripsi body request/response** di Dart (`EncryptResponseInterceptor`,
   `aesEncryptReqDody`, `AesHeader`, `pointycastle`). Kunci tidak muncul sebagai
   string polos; kemungkinan di-derive/obfuscate dalam AOT.
6. **Permission luas**: lokasi presisi, kamera, mikrofon, MediaProjection,
   overlay (`SYSTEM_ALERT_WINDOW`), status ponsel dasar, media/storage, dan
   `QUERY_ALL_PACKAGES`-style `<queries>` untuk banyak aplikasi.
7. `allowBackup=false` dan `debuggable=false` (baik).

## 10. Keterbatasan Metodologi

- Analisis 100% statis; tidak ada traffic capture, instrumentasi dinamis, atau
  pengujian endpoint/aturan Firebase.
- Logika bisnis utama ada di Dart AOT (`libapp.so`); path API, header kustom,
  dan derivasi kunci tidak tersedia sebagai teks Java. `jadx` hanya
  mendekompilasi bridge Java/SDK dan melaporkan sebagian error decompile.
- Nilai sensitif sengaja diredaksi; verifikasi integritas memakai SHA-256 di
  `secrets_redacted.json`.
