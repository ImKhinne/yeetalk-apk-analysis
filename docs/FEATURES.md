# Fitur

Sumber bukti: nama modul `package:yeetalk_flutter/...` di `libapp.so`, aset
Lottie bottom-nav, manifest, dan library native.

## Navigasi Utama

Tab bottom-nav: chat, match, mine, moment, room.

## Modul Fitur (Dart)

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

## Fitur yang Terlihat

- **Chat & pesan realtime** — Tencent IM SDK (`libImSDK.so`), FCM untuk push.
- **Voice/video call & live room** — Agora RTC, Zego, Tencent LiteAV/TRTC,
  WebRTC (`www.webrtc.org`), `TransitActivity`, permission kamera/mikrofon.
- **Terjemahan & pembelajaran bahasa** — `FlutterTranslateContainerActivity`,
  `translate_content_data.dart`, model `tflite_langid.tflite.jpg`, `assets/dic`,
  `countries.json`.
- **Moment / posting** — aset `lav_home_tab_moment*.json`, modul `relation`.
- **Profil & relasi** — modul `page/user`, `page/relation`, `relation_*`.
- **Love Manor / pet / dekorasi / gift wall** — modul `page/manor` (144 file),
  `page/pet` (64), `page/decorate` (32), `page/love_manor` (28),
  `page/gift_wall` (21).
- **Monetisasi** — VIP, koin/penarikan (H5 `withdraw`, `ybean`), Alipay
  `PayResultActivity`, Google Play Billing, iklan ter-mediasi (AdMob, Meta,
  Mintegral, Pangle, Vungle, UMeng).

## Library Terdeteksi

Agora RTC, Alipay SDK, Dart AOT (Flutter app), Firebase, Firebase Crashlytics, Flutter, Flutter engine, ML Kit, ML Kit Language ID, Meta Audience Network, Protobuf, Tencent Bugly, Tencent IM SDK, Tencent LiteAV/TRTC, Tencent MMKV, Zego RTC.

## Aktivitas

- `com.alipay.sdk.app.APayEntranceActivity`
- `com.alipay.sdk.app.AlipayResultActivity`
- `com.alipay.sdk.app.H5AuthActivity`
- `com.alipay.sdk.app.H5OpenAuthActivity`
- `com.alipay.sdk.app.H5PayActivity`
- `com.alipay.sdk.app.PayResultActivity`
- `com.android.billingclient.api.ProxyBillingActivity`
- `com.android.billingclient.api.ProxyBillingActivityV2`
- `com.blankj.utilcode.util.UtilsTransActivity`
- `com.blankj.utilcode.util.UtilsTransActivity4MainProcess`
- `com.bytedance.sdk.openadsdk.activity.TTFullWebActivity`
- `com.bytedance.sdk.openadsdk.activity.TTRewardWebActivity`
- `com.bytedance.sdk.openadsdk.activity.single.IABLandingPageActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTAdActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTAppOpenAdActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTAppOpenAdTransActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTCeilingLandingPageActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTDelegateActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTDynamicLinkActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTFullScreenExpressVideoActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTFullScreenVideoActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTHistoryActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTHistoryLandingPageActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTLandingPageActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTPlayableLandingPageActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTRewardExpressVideoActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTRewardVideoActivity`
- `com.bytedance.sdk.openadsdk.activity.single.TTVideoLandingPageLink2Activity`
- `com.bytedance.sdk.openadsdk.activity.single.TTWebsiteActivity`
- `com.facebook.CustomTabActivity`
- `com.facebook.CustomTabMainActivity`
- `com.facebook.FacebookActivity`
- `com.facebook.ads.AudienceNetworkActivity`
- `com.google.android.gms.auth.api.signin.internal.SignInHubActivity`
- `com.google.android.gms.common.api.GoogleApiActivity`
- `com.google.android.libraries.ads.mobile.sdk.common.AdActivity`
- `com.google.android.play.core.common.PlayCoreDialogWrapperActivity`
- `com.google.android.play.core.hsdp.service.HsdpShimActivity`
- `com.idlefish.flutterboost.containers.FlutterBoostActivity`
- `com.imback.ad.SplashAdActivity`
- `com.imback.call.core.CallCoreActivity`
- `com.imback.call.invite.CallInviteWaitingActivity`
- `com.imback.call.match.CallMatchActivity`
- `com.imback.chat.call.discuss.ChatCallDiscussDialogActivity`
- `com.imback.chat.call.page.ChatCallActivity`
- `com.imback.chat.call.records.ChatCallRecordsActivity`
- `com.imback.chat.chat.ChatActivity`
- `com.imback.chat.chat.custom_face.add_preview.CustomFaceAddPreviewActivity`
- `com.imback.chat.chat.custom_face.manager.CustomFaceManagerActivity`
- `com.imback.chat.chat.custom_face.preview.CustomFacePreviewActivity`
- `com.imback.chat.chat.quote.QuotedTextMsgPreviewActivity`
- `com.imback.chat.conv.greet.GreetConvListActivity`
- `com.imback.chat.create.ChatMemberChooseActivity`
- `com.imback.chat.create.group.ChooseGroupActivity`
- `com.imback.chat.family.FamilyBenefitUpgradeDialog`
- `com.imback.chat.family.FamilyChatActivity`
- `com.imback.chat.family.guide.FamilyGuideDialog`
- `com.imback.chat.family.invite.FamilyChatInviteActivity`
- `com.imback.chat.family.invite.group.FamilyChatInviteGroupActivity`
- `com.imback.chat.family.online.FamilyOnlineMemberDetailActivity`
- `com.imback.chat.family.setting.FamilyChatSettingActivity`
- `com.imback.chat.invite.GroupChatInviteActivity`
- `com.imback.chat.media.MediaPreviewActivity`
- `com.imback.chat.room.conv.RoomChatDialog`
- `com.imback.chat.room.conv.RoomConvListDialog`
- `com.imback.chat.room.conv.RoomGreetListDialog`
- `com.imback.chat.setting.c2c.ChatSettingActivity`
- `com.imback.chat.setting.group.GroupChatSettingActivity`
- `com.imback.chat.setting.group.apply.GroupApplyActivity`
- `com.imback.chat.setting.group.edit.UpdateGroupIntroduceActivity`
- `com.imback.chat.setting.group.edit.UpdateGroupNameActivity`
- `com.imback.chat.setting.group.introduce.GroupIntroduceActivity`
- `com.imback.chat.setting.group.manager.AddGroupManagerActivity`
- `com.imback.chat.setting.group.manager.SetGroupManagerActivity`
- `com.imback.chat.setting.group.member.GroupMemberActivity`
- `com.imback.flutter_container.FlutterContainerActivity`
- `com.imback.flutter_container.FlutterTranslateContainerActivity`
- `com.imback.google.login.email.InputEmailAccountActivity`
- `com.imback.google.login.email.LoginByEmailActivity`
- `com.imback.home.HomeActivity`
- `com.imback.home.real_name_auth.RealNameAuthActivity`
- `com.imback.home.update.AppForceUpdateActivity`
- `com.imback.home.vpn.BlockVpnDialog`
- `com.imback.language.InterestLanguageActivity`
- `com.imback.language.LanguageLevelActivity`
- `com.imback.language.NativeLanguageActivity`
- `com.imback.language.TranslateLangActivity`
- `com.imback.language.filter.FilterLangActivity`
- `com.imback.language.interest.ModifyInterestLangActivity`
- `com.imback.login.account.DeviceRegisteredAccountDialogActivity`
- `com.imback.login.area.ChooseRegionCodeActivity`
- `com.imback.login.hobbies.SelectHobbiesActivity`
- `com.imback.login.login.LoginActivity`
- `com.imback.login.login.code.InputCodeActivity`
- `com.imback.login.login.phone.InputPhoneActivity`
- `com.imback.login.register.ChooseRegionActivity`
- `com.imback.login.register.SubmitBasicInfoActivity`
- `com.imback.login.register.SubmitLanguageInfoActivity`
- `com.imback.match.filter.MatchFilterSettingActivity`
- `com.imback.match.filter.region.FilterRegionActivity`
- `com.imback.match.search.SearchActivity`
- `com.imback.media.preview.PicPreviewActivity`
- `com.imback.media.preview.VideoPreViewActivity`
- `com.imback.moment.like.MomentLikesActivity`
- `com.imback.moment.moment.MomentActivity`
- `com.imback.moment.notice.MomentNoticeActivity`
- `com.imback.moment.publish.PublishMomentActivity`
- `com.imback.moment.publish.statement.ChooseVideoMomentStatementOptionActivity`
- `com.imback.moment.publish.template.LoveManorMomentTemplateActivity`
- `com.imback.palpal.splash.SplashActivity`
- `com.imback.palpal.transit.TransitActivity`
- `com.imback.palpal.wxapi.WXEntryActivity`
- `com.imback.palpal.wxapi.WXPayEntryActivity`
- `com.imback.relation.detail.RelationDetailActivity`
- `com.imback.relation.invite.RelationInviteChooseActivity`
- `com.imback.room.core.RoomActivity`
- `com.imback.room.core.self_game.convene.RoomSelfGameConveneDialog`
- `com.imback.room.create.CreateRoomActivity`
- `com.imback.room.finish.RoomFinishedActivity`
- `com.imback.room.float.HandleRoomNotificationClickActivity`
- `com.imback.room.rain.RedPacketRainDialog`
- `com.imback.room.share.RoomShareActivity`
- `com.imback.tanslate.TranslateActivity`
- `com.imback.user.about.AboutAppActivity`
- `com.imback.user.account.AccountActivity`
- `com.imback.user.account.authentication.AuthenticationActivity`
- `com.imback.user.account.bind.BindPhoneActivity`
- `com.imback.user.account.bind.VerifyBindPhoneCodeActivity`
- `com.imback.user.account.bind.VerifyPhoneActivity`
- `com.imback.user.account.delete.DeleteAccountActivity`
- `com.imback.user.account.delete.DeleteAccountReasonActivity`
- `com.imback.user.account.safe.BindMoreLoginMethodDialogActivity`
- `com.imback.user.alias.EditUserAliasActivity`
- `com.imback.user.anti_harass.AntiHarassActivity`
- `com.imback.user.blacklist.BlacklistActivity`
- `com.imback.user.celebrity_identity_card.CelebrityIdentityCardActivity`
- `com.imback.user.city.UpdateSiteActivity`
- `com.imback.user.contact.CommonChooseContactActivity`
- `com.imback.user.edit.EditNicknameActivity`
- `com.imback.user.edit.EditProfileActivity`
- `com.imback.user.edit.avatar.HistoryAvatarPreviewActivity`
- `com.imback.user.edit.avatar.UpdateAvatarActivity`
- `com.imback.user.edit.hobbies.UpdateHobbiesActivity`
- `com.imback.user.edit.introduce.UpdateIntroduceActivity`
- `com.imback.user.edit.lang.UpdateUserLangActivity`
- `com.imback.user.float_window.FloatWindowSettingActivity`
- `com.imback.user.follow.FollowActivity`
- `com.imback.user.follower.FansActivity`
- `com.imback.user.homepage.OtherHomepageActivityV2`
- `com.imback.user.homepage.gift_wall.detail.GiftWallDetailActivity`
- `com.imback.user.homepage.gift_wall.ranking.HomepageGiftWallGiftDetailDialog`
- `com.imback.user.lang.AppLangActivity`
- `com.imback.user.log.SubmitLogActivity`
- `com.imback.user.mine.HomepageActivity`
- `com.imback.user.moment_blacklist.MomentBlackListActivity`
- `com.imback.user.noble.MyNobleActivity`
- `com.imback.user.noble.identity.NobleIdentityCardDialog`
- `com.imback.user.noble.upgrade.NobleUpgradeDialogActivity`
- `com.imback.user.notification.PushNotificationActivity`
- `com.imback.user.report.ReportActivity`
- `com.imback.user.setting.SettingActivity`
- `com.imback.user.setting.dark.DarkModelSettingActivity`
- `com.imback.user.setting.more.MoreSettingActivity`
- `com.imback.user.setting.online.HiddenOnlineSettingActivity`
- `com.imback.user.teen_mode.CloseTeenModeActivity`
- `com.imback.user.teen_mode.ForgetTeenModePwdActivity`
- `com.imback.user.teen_mode.TeenModeActivity`
- `com.imback.user.teen_mode.pwd.ModifyTeenModePwdActivity`
- `com.imback.user.teen_mode.pwd.SetTeenModePwdActivity`
- `com.imback.user.test.TestActivity`
- `com.imback.user.tourist.UpdateTouristPlaceActivity`
- `com.imback.user.translate.SetTranslateLangActivity`
- `com.imback.user.vip.BuyVipActivity`
- `com.imback.user.vip.homepage.HomepageVipActivity`
- `com.imback.user.visitor.UserVisitorsActivity`
- `com.imback.wallet.bind.BindAlipayAccountActivity`
- `com.imback.wallet.bind.BoundAlipayAccountActivity`
- `com.imback.wallet.coin.charge.YeeCoinChargeDialog`
- `com.imback.wallet.discount.DiscountPackageActivity`
- `com.imback.wallet.gift.GiftRecordActivity`
- `com.imback.wallet.home.WalletActivity`
- `com.imback.wallet.withdraw.apply.ConfirmWithdrawAmountActivity`
- `com.imback.wallet.withdraw.apply.ConfirmWithdrawInfoActivity`
- `com.imback.wallet.withdraw.record.WithdrawRecordActivity`
- `com.imback.wallet.withdraw.summary.WithdrawSummaryActivity`
- `com.imback.web.CommonTransparentWebActivity`
- `com.imback.web.CommonWebActivity`
- `com.imback.web.CommonWebDialog`
- `com.luck.picture.lib.basic.PictureSelectorSupporterActivity`
- `com.luck.picture.lib.basic.PictureSelectorTransparentActivity`
- `com.mbridge.msdk.activity.MBCommonActivity`
- `com.mbridge.msdk.config.activity.MBRewardVideoActivity`
- `com.mbridge.msdk.out.LoadingActivity`
- `com.mbridge.msdk.reward.player.MBRewardVideoActivity`
- `com.tencent.liteav.audio2.permission.PermissionActivity`
- `com.tencent.rtmp.video.TXScreenCapture$TXScreenCaptureAssistantActivity`
- `com.vungle.ads.internal.embeddedbrowser.EmbeddedBrowserActivity`
- `com.vungle.ads.internal.ui.VungleActivity`
- `com.yalantis.ucrop.UCropActivity`
- `com.yalantis.ucrop.UCropMultipleActivity`
- `io.agora.rtc2.extensions.MediaProjectionMgr$LocalScreenCaptureAssistantActivity`
- `io.flutter.embedding.android.FlutterActivity`
