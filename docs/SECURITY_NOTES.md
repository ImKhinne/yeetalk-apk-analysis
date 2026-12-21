# Catatan Keamanan (Analisis Statis)

## Temuan

| Tingkat | Temuan | Bukti |
|---|---|---|
| Sedang | Cleartext traffic diizinkan | `usesCleartextTraffic=true`; `res/xml/jz_network_security_config.xml` base-config `cleartextTrafficPermitted="true"`; domain `tcdn.palpalapp.com`, `h5.meetu.ltd`, IP `13.214.114.99` |
| Sedang | 16 komponen exported, termasuk deep link dan activity pembayaran | `yeetalk://splash`, `yeetalk://transit`, `palpal01190892://palpal.com/user/realname`, `PayResultActivity`, `WXEntryActivity`, Facebook provider |
| Sedang | Endpoint test/gray ikut ter-bundle | `test-api.palpalapp.com`, `appapi-gray.palpalapp.com`, `test-h5.palpalapp.com`, `h5-gray.palpalapp.com` |
| Rendah | Identifier SDK publik tertanam | Google API key `AIza...XT8c`, PAG `mainAppKey`, Facebook app ID/token (diredaksi) |
| Info | Firebase Realtime Database URL terlihat | `palpal-db088.firebaseio.com` (aturan tidak diuji) |
| Info | Enkripsi body AES di Dart | `EncryptResponseInterceptor`, `aesEncryptReqDody`, `AesHeader`, `pointycastle`; kunci tidak ditemukan sebagai string polos |
| Info | Permission sensitif luas | Lokasi presisi, kamera, mikrofon, MediaProjection, overlay, status ponsel, media/storage |

## Konfigurasi Jaringan

- `res/xml/jz_network_security_config.xml` — base-config cleartext: `true`
- `res/xml/network_security_config.xml` — base-config cleartext: `None`
  - domain `tcdn.palpalapp.com` includeSubdomains=`true` cleartext='true'
  - domain `h5.meetu.ltd` includeSubdomains=`true` cleartext='true'
  - domain `13.214.114.99` includeSubdomains=`true` cleartext='true'

## Permission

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

## Rekomendasi Perbaikan

1. Hapus base-config cleartext; batasi `domain-config` hanya untuk host yang
   benar-benar memerlukan HTTP dan rencanakan migrasi HTTPS.
2. Audit `exported=true` pada activity deep link/pembayaran; tambahkan validasi
   parameter, autentikasi sesi, dan batasi intent-filter ke skema yang perlu.
3. Keluarkan endpoint test/gray dari build produksi atau lindungi dengan
   jaringan internal.
4. Pastikan aturan Firebase Realtime Database menolak akses publik.
5. Review use-case permission lokasi/lokasi presisi, MediaProjection, overlay,
   dan `READ_BASIC_PHONE_STATE`; minta hanya saat fitur membutuhkan.

## Batasan

Tidak ada pengujian aktif terhadap endpoint, bypass keamanan, atau pemeriksaan
aturan backend. Semua temuan berasal dari artefak APK dan dapat berubah di
versi berikutnya.
