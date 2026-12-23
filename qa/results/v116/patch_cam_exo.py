# -*- coding: utf-8 -*-
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
main = root / "src/ru/mobile/slicer/MainActivity.java"
text = main.read_text(encoding="utf-8")

start = text.find("void playTunnelCamera(")
if start < 0:
    raise SystemExit("playTunnelCamera not found")
end = text.find("void playJpegCamera(", start)
if end < 0:
    raise SystemExit("playJpegCamera not found")

parts = [
    'void playTunnelCamera(Dialog d,LinearLayout card,String target,CameraEndpoint ep,String code,String pin){',
    'if(cameraDialog!=d||!target.equals(printer)||!activityVisible||cameraMediaPlayer!=null||cameraPlayer!=null)return;',
    'View prior=card.findViewWithTag("cameraResult");if(prior!=null)card.removeView(prior);',
    'android.view.TextureView surface=new android.view.TextureView(this);',
    'surface.setContentDescription(UiLanguage.tr("Видео с камеры принтера"));',
    'card.addView(surface,0,new LinearLayout.LayoutParams(-1,dp(180)));',
    'TextView status=label("Подключение к камере…",13,GRAY);status.setTag("cameraResult");card.addView(status,1);',
    'new Thread(()->{',
    'String closed=CameraRtspTunnel.probeClosedReason(ep.ip,ep.port);',
    'if(closed!=null){runOnUiThread(()->{if(cameraDialog==d){card.removeView(surface);showCameraAction(card,d,target,closed,CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}});return;}',
    'try{',
    'CameraRtspTunnel tunnel=new CameraRtspTunnel(ep.ip,ep.port,"bblp",code,ep.path,pin);tunnel.start();String url=tunnel.localUrl();',
    'runOnUiThread(()->{',
    'if(cameraDialog!=d||!activityVisible||!target.equals(printer)){try{tunnel.stop();}catch(Exception ignored){}return;}',
    'cameraTunnel=tunnel;',
    'try{',
    'androidx.media3.exoplayer.ExoPlayer player=new androidx.media3.exoplayer.ExoPlayer.Builder(this).setLoadControl(new androidx.media3.exoplayer.DefaultLoadControl.Builder().setBufferDurationsMs(1500,5000,500,1000).build()).build();',
    'cameraPlayer=player;player.setVolume(0f);player.setVideoTextureView(surface);',
    'player.addListener(new androidx.media3.common.Player.Listener(){',
    'public void onRenderedFirstFrame(){if(cameraPlayer==player)status.setText(UiLanguage.tr("● Видео в реальном времени"));}',
    'public void onPlayerError(androidx.media3.common.PlaybackException e){if(cameraPlayer==player){releaseCameraPlayer();try{card.removeView(surface);}catch(Exception ignored){}String msg=CameraFailure.describe(e,e.getErrorCodeName());showCameraAction(card,d,target,msg,CameraFailure.actionHint(msg),()->connectSecureCamera(d,card,target,null));}}',
    '});',
    'androidx.media3.exoplayer.rtsp.RtspMediaSource src=new androidx.media3.exoplayer.rtsp.RtspMediaSource.Factory().setForceUseRtpTcp(true).setDebugLoggingEnabled(false).setTimeoutMs(15000).createMediaSource(androidx.media3.common.MediaItem.fromUri(url));',
    'player.setMediaSource(src);player.prepare();player.play();',
    '}catch(Throwable e){releaseCameraPlayer();try{card.removeView(surface);}catch(Exception ignored){}showCameraAction(card,d,target,"Не удалось открыть защищённое видео",CameraFailure.actionHint(""),()->connectSecureCamera(d,card,target,null));}',
    '});',
    '}catch(Exception e){runOnUiThread(()->{if(cameraDialog==d){try{card.removeView(surface);}catch(Exception ignored){}showCameraAction(card,d,target,"Туннель камеры не запущен",CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}});}',
    '}).start();}',
]
new_method = "".join(parts)
main.write_text(text[:start] + new_method + "\n " + text[end:], encoding="utf-8")
print("patched playTunnelCamera bytes", len(new_method))

# CameraFailure: treat leftover MediaPlayer what-codes if any path still uses PLAY N
cf = root / "src/ru/mobile/slicer/CameraFailure.java"
cft = cf.read_text(encoding="utf-8")
marker = 'java.util.regex.Matcher r=java.util.regex.Pattern.compile("(?i)\\\\b(OPTIONS|DESCRIBE|SETUP|PLAY)\\\\s+(\\\\d{3})\\\\b").matcher(m);'
# actual file content uses single backslashes in source
needle = 'java.util.regex.Matcher r=java.util.regex.Pattern.compile("(?i)\\b(OPTIONS|DESCRIBE|SETUP|PLAY)\\s+(\\d{3})\\b").matcher(m);'
insert = (
    'if("PLAY 100".equals(m)||"PLAY 1".equals(m)){'
    'category="PLAY 100".equals(m)?"Служба видео на телефоне остановилась":"Плеер не смог открыть поток";'
    'detail="PLAY 100".equals(m)?"MEDIA_ERROR_SERVER_DIED":"MEDIA_ERROR_UNKNOWN";break;}'
)
if "MEDIA_ERROR_SERVER_DIED" not in cft and needle in cft:
    cft = cft.replace(needle, insert + needle, 1)
    cf.write_text(cft, encoding="utf-8")
    print("patched CameraFailure")
else:
    print("CameraFailure skip", "MEDIA_ERROR_SERVER_DIED" in cft, needle in cft)

# bump build-apk.sh 116 -> 117
build = root / "build-apk.sh"
bt = build.read_text(encoding="utf-8")
bt2 = bt.replace("v116", "v117").replace('versionCode="116" android:versionName="0.116"', 'versionCode="117" android:versionName="0.117"').replace("MobileSlicer-v0.116.apk", "MobileSlicer-v0.117.apk")
if bt2 == bt:
    raise SystemExit("build-apk.sh unchanged")
build.write_text(bt2, encoding="utf-8")
print("bumped build-apk.sh")

notes = root / "assets/update-notes.txt"
notes.write_text(
    "version=117\n"
    "title=Камера H2C: ExoPlayer через туннель · v0.117\n"
    "changes=\n"
    "• Живое видео H2C: ExoPlayer вместо MediaPlayer (исправление ложного «PLAY 100»)\n"
    "• Код доступа берётся из сохранённого Wi‑Fi / Bambu Studio\n"
    "• Всё из v0.116: состояние печати при крупном шрифте, AMS без лишнего confirm\n"
    "verify=\n"
    "• Печать → Подключить H2C → Камера → Смотреть: кадр / «Видео в реальном времени»\n"
    "• Печать: статус, пауза/стоп видны\n"
    "• Камера при ошибке: понятная причина и «Исправить»\n"
    "status=Экспериментальная. После QA — только тогда рабочий Drive.\n",
    encoding="utf-8",
)
print("notes ok")
print("DONE")
