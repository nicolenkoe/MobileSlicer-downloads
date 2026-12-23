# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\Админ\Documents\MobileSlicer\src\ru\mobile\slicer\MainActivity.java")
t = p.read_text(encoding="utf-8")

old = "CameraStage cameraStage; LinearLayout cameraCard; FrameLayout cameraWrap; TextView cameraExpandBtn;"
new = "CameraStage cameraStage; LinearLayout cameraCard; FrameLayout cameraWrap; TextView cameraExpandBtn; int cameraSavedOrientation=-1;"
if old not in t:
    raise SystemExit("field missing")
t = t.replace(old, new, 1)

helper = (
    "int cameraPreviewHeight(){int w=Math.max(dp(240),getResources().getDisplayMetrics().widthPixels-dp(24));"
    "return Math.max(dp(280),Math.round(w*9f/16f));}\n"
    " void showCameraPanel(Dialog d){d.show();if(d.getWindow()!=null){d.getWindow().setBackgroundDrawable("
    "new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));"
    "d.getWindow().setLayout(getResources().getDisplayMetrics().widthPixels-dp(8),-2);}}\n"
    " void restoreCameraOrientation(){if(cameraSavedOrientation!=-1){setRequestedOrientation(cameraSavedOrientation);cameraSavedOrientation=-1;}}\n "
)
if "int cameraPreviewHeight()" not in t:
    needle = "void attachCameraStage(LinearLayout card,View surface){"
    if needle not in t:
        raise SystemExit("attach missing")
    t = t.replace(needle, helper + needle, 1)

t = t.replace(
    "card.addView(wrap,0,new LinearLayout.LayoutParams(-1,dp(240)));",
    "card.addView(wrap,0,new LinearLayout.LayoutParams(-1,cameraPreviewHeight()));",
)
t = t.replace(
    "if(cameraWrap!=null)cameraWrap.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(240)));if(cameraCard!=null)cameraCard.addView(cameraWrap,0,new LinearLayout.LayoutParams(-1,dp(240)));",
    "if(cameraWrap!=null)cameraWrap.setLayoutParams(new LinearLayout.LayoutParams(-1,cameraPreviewHeight()));if(cameraCard!=null)cameraCard.addView(cameraWrap,0,new LinearLayout.LayoutParams(-1,cameraPreviewHeight()));",
)

old = (
    'void expandCamera(){if(cameraWrap==null||cameraStage==null||cameraFullDialog!=null||cameraDialog==null)return;'
    'ViewGroup parent=(ViewGroup)cameraWrap.getParent();if(parent!=null)parent.removeView(cameraWrap);'
    'Dialog f=new Dialog(this,android.R.style.Theme_Black_NoTitleBar_Fullscreen);cameraFullDialog=f;'
    'f.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panel=col();panel.setBackgroundColor(0xFF000000);'
    'panel.setLayoutParams(new ViewGroup.LayoutParams(-1,-1));cameraStage.setExpandAction(null);'
    'if(cameraExpandBtn!=null){cameraExpandBtn.setText("⛶");cameraExpandBtn.setContentDescription(UiLanguage.tr("Свернуть видео"));}'
    'cameraWrap.setLayoutParams(new LinearLayout.LayoutParams(-1,0,1));panel.addView(cameraWrap,new LinearLayout.LayoutParams(-1,0,1));'
    'action(panel,"Закрыть полный экран",GREEN,()->collapseCamera());f.setContentView(panel,new ViewGroup.LayoutParams(-1,-1));'
)
new = (
    'void expandCamera(){if(cameraWrap==null||cameraStage==null||cameraFullDialog!=null||cameraDialog==null)return;'
    'cameraSavedOrientation=getRequestedOrientation();setRequestedOrientation(android.content.pm.ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);'
    'ViewGroup parent=(ViewGroup)cameraWrap.getParent();if(parent!=null)parent.removeView(cameraWrap);'
    'Dialog f=new Dialog(this,android.R.style.Theme_Black_NoTitleBar_Fullscreen);cameraFullDialog=f;'
    'f.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panel=col();panel.setBackgroundColor(0xFF000000);'
    'panel.setLayoutParams(new ViewGroup.LayoutParams(-1,-1));cameraStage.setExpandAction(null);cameraStage.setCover(true);'
    'if(cameraExpandBtn!=null){cameraExpandBtn.setText("⛶");cameraExpandBtn.setContentDescription(UiLanguage.tr("Свернуть видео"));}'
    'cameraWrap.setLayoutParams(new LinearLayout.LayoutParams(-1,-1));panel.addView(cameraWrap,new LinearLayout.LayoutParams(-1,-1));'
    'f.setContentView(panel,new ViewGroup.LayoutParams(-1,-1));'
)
if old not in t:
    raise SystemExit("expandCamera block missing")
t = t.replace(old, new, 1)

old = (
    "void restoreCameraStage(){if(cameraWrap==null)return;ViewGroup parent=(ViewGroup)cameraWrap.getParent();"
    "if(parent!=null)parent.removeView(cameraWrap);if(cameraStage!=null){cameraStage.resetZoom();cameraStage.setExpandAction(()->expandCamera());}"
)
new = (
    "void restoreCameraStage(){restoreCameraOrientation();if(cameraWrap==null)return;ViewGroup parent=(ViewGroup)cameraWrap.getParent();"
    "if(parent!=null)parent.removeView(cameraWrap);if(cameraStage!=null){cameraStage.setCover(false);cameraStage.resetZoom();cameraStage.setExpandAction(()->expandCamera());}"
)
if old not in t:
    raise SystemExit("restore missing")
t = t.replace(old, new, 1)

a = 'action(panel,"Закрыть",GRAY,()->closeCamera());d.setOnDismissListener(x->{if(cameraDialog==d){cameraDialog=null;releaseCameraPlayer();}});showThemePanel(d);return;}'
b = 'action(panel,"Закрыть",GRAY,()->closeCamera());d.setOnDismissListener(x->{if(cameraDialog==d){cameraDialog=null;releaseCameraPlayer();}});showCameraPanel(d);return;}'
if a not in t:
    raise SystemExit("wifi gate show missing")
t = t.replace(a, b, 1)

a = "if(cameraVideo!=null){cameraVideo.stopPlayback();cameraVideo=null;}}});showThemePanel(d);boolean auto="
b = "if(cameraVideo!=null){cameraVideo.stopPlayback();cameraVideo=null;}}});showCameraPanel(d);boolean auto="
if a not in t:
    raise SystemExit("openCamera show missing")
t = t.replace(a, b, 1)

p.write_text(t, encoding="utf-8")
print("patched")
print("preview", t.count("cameraPreviewHeight"))
print("showCameraPanel", t.count("showCameraPanel"))
print("setCover", t.count("setCover"))
print("SENSOR_LANDSCAPE", t.count("SENSOR_LANDSCAPE"))
print("old 240 wrap", "LayoutParams(-1,dp(240))" in t)
