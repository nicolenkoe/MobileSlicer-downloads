# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\Админ\Documents\MobileSlicer\src\ru\mobile\slicer\MainActivity.java")
t = p.read_text(encoding="utf-8")

old_fields = "JpegCameraClient jpegCamera; android.widget.ImageView cameraImage; boolean cameraConnecting;"
new_fields = "JpegCameraClient jpegCamera; android.widget.ImageView cameraImage; boolean cameraConnecting; Dialog cameraFullDialog; CameraStage cameraStage; LinearLayout cameraCard;"
if old_fields not in t:
    raise SystemExit("fields not found")
t = t.replace(old_fields, new_fields, 1)

old_close = 'void closeCamera(){releaseCameraPlayer();cameraConnecting=false;cameraReading=false;if(cameraVideo!=null){try{cameraVideo.stopPlayback();}catch(Exception ignored){}cameraVideo=null;}Dialog d=cameraDialog;cameraDialog=null;if(d!=null&&d.isShowing())d.dismiss();}'
new_close = '''void closeCamera(){collapseCamera();releaseCameraPlayer();cameraConnecting=false;cameraReading=false;if(cameraVideo!=null){try{cameraVideo.stopPlayback();}catch(Exception ignored){}cameraVideo=null;}cameraStage=null;cameraCard=null;Dialog d=cameraDialog;cameraDialog=null;if(d!=null&&d.isShowing())d.dismiss();}
 void attachCameraStage(LinearLayout card,View surface){cameraCard=card;CameraStage stage=new CameraStage(this);stage.setContentDescription(surface.getContentDescription());stage.bind(surface,()->expandCamera());cameraStage=stage;card.addView(stage,0,new LinearLayout.LayoutParams(-1,dp(240)));sectionNote(card,"Нажмите видео — на весь экран. Щипок или двойное касание — увеличить.",GRAY);}
 void removeCameraStage(LinearLayout card){collapseCamera();if(cameraStage!=null){try{ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);}catch(Exception ignored){}cameraStage=null;}if(card!=null){View hint=null;for(int i=0;i<card.getChildCount();i++){View v=card.getChildAt(i);if(v instanceof TextView&&String.valueOf(((TextView)v).getText()).contains("Нажмите видео")){hint=v;break;}}if(hint!=null)card.removeView(hint);}}
 void expandCamera(){if(cameraStage==null||cameraFullDialog!=null||cameraDialog==null)return;ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);Dialog f=new Dialog(this);cameraFullDialog=f;f.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panel=col();panel.setBackgroundColor(0xFF000000);TextView hint=label("Щипок — увеличить. Назад или кнопка — закрыть.",13,WHITE);hint.setGravity(Gravity.CENTER);hint.setPadding(dp(12),dp(10),dp(12),dp(6));panel.addView(hint);cameraStage.setExpandAction(null);panel.addView(cameraStage,new LinearLayout.LayoutParams(-1,0,1));action(panel,"Закрыть полный экран",GREEN,()->collapseCamera());f.setContentView(panel);f.setCancelable(true);f.setOnDismissListener(x->{if(cameraFullDialog==f){cameraFullDialog=null;restoreCameraStage();}});f.show();if(f.getWindow()!=null){f.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.BLACK));f.getWindow().setLayout(-1,-1);}}
 void restoreCameraStage(){if(cameraStage==null)return;ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);cameraStage.resetZoom();cameraStage.setExpandAction(()->expandCamera());if(cameraCard!=null)cameraCard.addView(cameraStage,0,new LinearLayout.LayoutParams(-1,dp(240)));}
 void collapseCamera(){Dialog f=cameraFullDialog;cameraFullDialog=null;restoreCameraStage();if(f!=null&&f.isShowing())try{f.dismiss();}catch(Exception ignored){}}
 '''
if old_close not in t:
    raise SystemExit("closeCamera not found")
t = t.replace(old_close, new_close, 1)

# playTunnelCamera: wrap TextureView
old_tv = 'android.view.TextureView surface=new android.view.TextureView(this);surface.setContentDescription(UiLanguage.tr("Видео с камеры принтера"));card.addView(surface,0,new LinearLayout.LayoutParams(-1,dp(180)));'
new_tv = 'android.view.TextureView surface=new android.view.TextureView(this);surface.setContentDescription(UiLanguage.tr("Видео с камеры принтера"));attachCameraStage(card,surface);'
if old_tv not in t:
    raise SystemExit("tunnel TextureView attach not found")
t = t.replace(old_tv, new_tv, 1)
t = t.replace("if(cameraDialog==d){card.removeView(surface);showCameraAction(card,d,target,closed,CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}",
              "if(cameraDialog==d){removeCameraStage(card);showCameraAction(card,d,target,closed,CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}", 1)
t = t.replace("if(cameraPlayer==player){releaseCameraPlayer();try{card.removeView(surface);}catch(Exception ignored){}String msg=CameraFailure.describe(e,e.getErrorCodeName());showCameraAction(card,d,target,msg,CameraFailure.actionHint(msg),()->connectSecureCamera(d,card,target,null));}",
              "if(cameraPlayer==player){releaseCameraPlayer();try{removeCameraStage(card);}catch(Exception ignored){}String msg=CameraFailure.describe(e,e.getErrorCodeName());showCameraAction(card,d,target,msg,CameraFailure.actionHint(msg),()->connectSecureCamera(d,card,target,null));}", 1)
t = t.replace('}catch(Throwable e){releaseCameraPlayer();try{card.removeView(surface);}catch(Exception ignored){}showCameraAction(card,d,target,"Не удалось открыть защищённое видео",CameraFailure.actionHint(""),()->connectSecureCamera(d,card,target,null));}',
              '}catch(Throwable e){releaseCameraPlayer();try{removeCameraStage(card);}catch(Exception ignored){}showCameraAction(card,d,target,"Не удалось открыть защищённое видео",CameraFailure.actionHint(""),()->connectSecureCamera(d,card,target,null));}', 1)
t = t.replace('if(cameraDialog==d){try{card.removeView(surface);}catch(Exception ignored){}showCameraAction(card,d,target,"Туннель камеры не запущен",CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}',
              'if(cameraDialog==d){try{removeCameraStage(card);}catch(Exception ignored){}showCameraAction(card,d,target,"Туннель камеры не запущен",CameraCapability.liveviewHowTo(),()->refreshCamera(d,target));}', 1)

# playJpegCamera
old_img = 'android.widget.ImageView img=new android.widget.ImageView(this);img.setContentDescription(UiLanguage.tr("Кадр с камеры принтера"));img.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);img.setBackgroundColor(0xFF111111);card.addView(img,0,new LinearLayout.LayoutParams(-1,dp(180)));cameraImage=img;'
new_img = 'android.widget.ImageView img=new android.widget.ImageView(this);img.setContentDescription(UiLanguage.tr("Кадр с камеры принтера"));img.setScaleType(android.widget.ImageView.ScaleType.FIT_CENTER);img.setBackgroundColor(0xFF111111);attachCameraStage(card,img);cameraImage=img;'
if old_img not in t:
    raise SystemExit("jpeg ImageView attach not found")
t = t.replace(old_img, new_img, 1)
t = t.replace("releaseCameraPlayer();card.removeView(img);showCameraAction(card,d,target,message,CameraFailure.actionHint(message),()->connectSecureCamera(d,card,target,null));",
              "releaseCameraPlayer();removeCameraStage(card);showCameraAction(card,d,target,message,CameraFailure.actionHint(message),()->connectSecureCamera(d,card,target,null));", 1)
t = t.replace('releaseCameraPlayer();card.removeView(img);showCameraAction(card,d,target,"Не удалось открыть камеру A1","Проверьте Wi‑Fi и код с экрана принтера.",()->statusDialog(target));',
              'releaseCameraPlayer();removeCameraStage(card);showCameraAction(card,d,target,"Не удалось открыть камеру A1","Проверьте Wi‑Fi и код с экрана принтера.",()->statusDialog(target));', 1)

# openCamera: drop extra Watch button, auto-start
t = t.replace('action(card,"▶ Смотреть видео",GREEN,()->startCameraWatch(d,card,target));', '')
# leftover https branch still has Смотреть видео with a long lambda — replace that whole action with auto later
# Find remaining Смотреть
if t.count("Смотреть видео") > 1:
    print("WARN remaining Смотреть count", t.count("Смотреть видео"))

old_end = 'action(card,"↻ Обновить сведения",GREEN,()->refreshCamera(d,target));action(panel,"Закрыть",GRAY,()->closeCamera());d.setOnDismissListener(x->{if(cameraDialog==d){cameraDialog=null;releaseCameraPlayer();if(cameraVideo!=null){cameraVideo.stopPlayback();cameraVideo=null;}}});showThemePanel(d);}'
new_end = 'action(card,"↻ Обновить сведения",GREEN,()->refreshCamera(d,target));action(panel,"Закрыть",GRAY,()->closeCamera());d.setOnDismissListener(x->{if(cameraDialog==d){cameraDialog=null;collapseCamera();releaseCameraPlayer();if(cameraVideo!=null){cameraVideo.stopPlayback();cameraVideo=null;}}});showThemePanel(d);boolean auto=!(ip.isEmpty()||SecretStore.load(this,target).isEmpty())&&!"disabled".equals(cap.mode)&&(isA1(target)||"rtsps".equals(cap.mode)||(isH2c(target)&&("unknown".equals(cap.mode)||"none".equals(cap.mode)))||!cap.video.isEmpty());if(auto){final LinearLayout watchCard=card;d.getWindow().getDecorView().post(()->{if(cameraDialog==d&&activityVisible){if(!cap.video.isEmpty()&&!isA1(target)&&!"rtsps".equals(cap.mode)&&!(isH2c(target)&&("unknown".equals(cap.mode)||"none".equals(cap.mode)))){if(cameraVideo!=null)return;android.widget.VideoView v=new android.widget.VideoView(this);cameraVideo=v;v.setContentDescription(UiLanguage.tr("Видео с камеры"));attachCameraStage(watchCard,v);v.setOnErrorListener((mp,a,b)->{if(cameraDialog==d)showCameraAction(watchCard,d,target,"Видеопоток недоступен","Проверьте Wi‑Fi и обновите сведения.",()->refreshCamera(d,target));try{v.stopPlayback();}catch(Exception ignored){}removeCameraStage(watchCard);if(cameraVideo==v)cameraVideo=null;return true;});v.setOnPreparedListener(mp->{if(cameraDialog==d&&activityVisible)v.start();else v.stopPlayback();});if(cameraVideo==v)v.setVideoURI(android.net.Uri.parse(cap.video));}else startCameraWatch(d,watchCard,target);}});}}'
if old_end not in t:
    raise SystemExit("openCamera end not found")
t = t.replace(old_end, new_end, 1)

# Remove leftover https Смотреть action if still present
marker = 'else if(!cap.video.isEmpty()){sectionNote(card,cap.description(),GREEN);action(card,"▶ Смотреть видео",GREEN,()->{'
idx = t.find(marker)
if idx >= 0:
    # replace with just the note; auto-start handles playback
    end = t.find("}else{sectionNote(card,cap.description(),GRAY);", idx)
    if end < 0:
        raise SystemExit("https branch end not found")
    t = t[:idx] + 'else if(!cap.video.isEmpty()){sectionNote(card,cap.description(),GREEN);' + t[end+1:]
    print("removed https Смотреть action")

p.write_text(t, encoding="utf-8")
print("MainActivity patched")
print("Смотреть left", t.count("Смотреть видео"))
print("attachCameraStage", t.count("attachCameraStage"))
print("expandCamera", t.count("expandCamera"))

cap = Path(r"C:\Users\Админ\Documents\MobileSlicer\src\ru\mobile\slicer\CameraCapability.java")
c = cap.read_text(encoding="utf-8")
c = c.replace("Затем нажмите «Обновить сведения» и снова «Смотреть видео».", "Затем нажмите «Обновить сведения» — видео откроется само.")
cap.write_text(c, encoding="utf-8")

bp = Path(r"C:\Users\Админ\Documents\MobileSlicer\build-apk.sh")
b = bp.read_text(encoding="utf-8").replace("v119", "v120").replace("0.119", "0.120").replace('versionCode="119"', 'versionCode="120"')
if "v120" not in b or "0.120" not in b:
    raise SystemExit("version bump failed")
bp.write_text(b, encoding="utf-8")
Path(r"C:\Users\Админ\Documents\MobileSlicer\VERSION.txt").write_text("v0.120\n", encoding="utf-8")
Path(r"C:\Users\Админ\Documents\MobileSlicer\assets\update-notes.txt").write_text(
    "version=120\n"
    "title=Камера на весь экран · v0.120\n"
    "changes=\n"
    "• Кнопка «Камера» сразу открывает видео, без второго нажатия «Смотреть видео»\n"
    "• Нажатие по видео раскрывает его на весь экран\n"
    "• Щипок или двойное касание увеличивает картинку, перетаскивание двигает увеличенный кадр\n"
    "verify=\n"
    "• Печать → Камера: поток стартует сам\n"
    "• Тап по видео → полный экран\n"
    "• Щипок увеличивает, «Закрыть полный экран» возвращает окно\n"
    "status=После проверки на Fold6 — рабочий Drive и GitHub.\n",
    encoding="utf-8",
)
print("version 0.120")
