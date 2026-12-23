# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\Админ\Documents\MobileSlicer\src\ru\mobile\slicer\MainActivity.java")
t = p.read_text(encoding="utf-8")

old_fields = "Dialog cameraFullDialog; CameraStage cameraStage; LinearLayout cameraCard;"
new_fields = "Dialog cameraFullDialog; CameraStage cameraStage; LinearLayout cameraCard; FrameLayout cameraWrap; TextView cameraExpandBtn;"
if old_fields not in t:
    raise SystemExit("fields missing")
t = t.replace(old_fields, new_fields, 1)

# Fix broken if/else from previous patch
broken = 'else if(!cap.video.isEmpty()){sectionNote(card,cap.description(),GREEN);else{sectionNote(card,cap.description(),GRAY);'
fixed = 'else if(!cap.video.isEmpty()){sectionNote(card,cap.description(),GREEN);}else{sectionNote(card,cap.description(),GRAY);'
if broken not in t:
    raise SystemExit("broken openCamera branch not found")
t = t.replace(broken, fixed, 1)

old_attach = 'void attachCameraStage(LinearLayout card,View surface){cameraCard=card;CameraStage stage=new CameraStage(this);stage.setContentDescription(surface.getContentDescription());stage.bind(surface,()->expandCamera());cameraStage=stage;card.addView(stage,0,new LinearLayout.LayoutParams(-1,dp(240)));sectionNote(card,"Нажмите видео — на весь экран. Щипок или двойное касание — увеличить.",GRAY);}'
new_attach = '''void attachCameraStage(LinearLayout card,View surface){removeCameraStage(card);cameraCard=card;CameraStage stage=new CameraStage(this);stage.setContentDescription(surface.getContentDescription());stage.bind(surface,()->expandCamera());cameraStage=stage;FrameLayout wrap=new FrameLayout(this);wrap.setTag("cameraWrap");cameraWrap=wrap;wrap.addView(stage,new FrameLayout.LayoutParams(-1,-1));TextView expand=label("⛶",22,GREEN);cameraExpandBtn=expand;expand.setContentDescription(UiLanguage.tr("Развернуть видео на весь экран"));expand.setGravity(Gravity.CENTER);expand.setMinWidth(dp(48));expand.setMinHeight(dp(48));expand.setBackground(outlined(palette.raised,palette.border,9));FrameLayout.LayoutParams ep=new FrameLayout.LayoutParams(dp(48),dp(48),Gravity.TOP|Gravity.RIGHT);ep.setMargins(dp(8),dp(8),dp(8),0);wrap.addView(expand,ep);expand.setOnClickListener(v->{if(cameraFullDialog!=null)collapseCamera();else expandCamera();});card.addView(wrap,0,new LinearLayout.LayoutParams(-1,dp(240)));sectionNote(card,"Значок ⛶ — на весь экран. Щипок или двойное касание — увеличить.",GRAY);}'''
if old_attach not in t:
    raise SystemExit("attachCameraStage not found")
t = t.replace(old_attach, new_attach, 1)

old_remove = 'void removeCameraStage(LinearLayout card){collapseCamera();if(cameraStage!=null){try{ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);}catch(Exception ignored){}cameraStage=null;}if(card!=null){View hint=null;for(int i=0;i<card.getChildCount();i++){View v=card.getChildAt(i);if(v instanceof TextView&&String.valueOf(((TextView)v).getText()).contains("Нажмите видео")){hint=v;break;}}if(hint!=null)card.removeView(hint);}}'
new_remove = 'void removeCameraStage(LinearLayout card){collapseCamera();if(cameraWrap!=null){try{ViewGroup parent=(ViewGroup)cameraWrap.getParent();if(parent!=null)parent.removeView(cameraWrap);}catch(Exception ignored){}cameraWrap=null;}cameraStage=null;cameraExpandBtn=null;if(card!=null){View hint=null;for(int i=0;i<card.getChildCount();i++){View v=card.getChildAt(i);if(v instanceof TextView&&String.valueOf(((TextView)v).getText()).contains("весь экран")){hint=v;break;}}if(hint!=null)card.removeView(hint);}}'
if old_remove not in t:
    raise SystemExit("removeCameraStage not found")
t = t.replace(old_remove, new_remove, 1)

old_expand = 'void expandCamera(){if(cameraStage==null||cameraFullDialog!=null||cameraDialog==null)return;ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);Dialog f=new Dialog(this);cameraFullDialog=f;f.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panel=col();panel.setBackgroundColor(0xFF000000);TextView hint=label("Щипок — увеличить. Назад или кнопка — закрыть.",13,WHITE);hint.setGravity(Gravity.CENTER);hint.setPadding(dp(12),dp(10),dp(12),dp(6));panel.addView(hint);cameraStage.setExpandAction(null);panel.addView(cameraStage,new LinearLayout.LayoutParams(-1,0,1));action(panel,"Закрыть полный экран",GREEN,()->collapseCamera());f.setContentView(panel);f.setCancelable(true);f.setOnDismissListener(x->{if(cameraFullDialog==f){cameraFullDialog=null;restoreCameraStage();}});f.show();if(f.getWindow()!=null){f.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.BLACK));f.getWindow().setLayout(-1,-1);}}'
new_expand = 'void expandCamera(){if(cameraWrap==null||cameraStage==null||cameraFullDialog!=null||cameraDialog==null)return;ViewGroup parent=(ViewGroup)cameraWrap.getParent();if(parent!=null)parent.removeView(cameraWrap);Dialog f=new Dialog(this);cameraFullDialog=f;f.requestWindowFeature(Window.FEATURE_NO_TITLE);LinearLayout panel=col();panel.setBackgroundColor(0xFF000000);cameraStage.setExpandAction(null);if(cameraExpandBtn!=null){cameraExpandBtn.setText("⛶");cameraExpandBtn.setContentDescription(UiLanguage.tr("Свернуть видео"));}panel.addView(cameraWrap,new LinearLayout.LayoutParams(-1,0,1));action(panel,"Закрыть полный экран",GREEN,()->collapseCamera());f.setContentView(panel);f.setCancelable(true);f.setOnDismissListener(x->{if(cameraFullDialog==f){cameraFullDialog=null;restoreCameraStage();}});f.show();if(f.getWindow()!=null){f.getWindow().setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.BLACK));f.getWindow().setLayout(-1,-1);f.getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);}}'
if old_expand not in t:
    raise SystemExit("expandCamera not found")
t = t.replace(old_expand, new_expand, 1)

old_restore = 'void restoreCameraStage(){if(cameraStage==null)return;ViewGroup parent=(ViewGroup)cameraStage.getParent();if(parent!=null)parent.removeView(cameraStage);cameraStage.resetZoom();cameraStage.setExpandAction(()->expandCamera());if(cameraCard!=null)cameraCard.addView(cameraStage,0,new LinearLayout.LayoutParams(-1,dp(240)));}'
new_restore = 'void restoreCameraStage(){if(cameraWrap==null)return;ViewGroup parent=(ViewGroup)cameraWrap.getParent();if(parent!=null)parent.removeView(cameraWrap);if(cameraStage!=null){cameraStage.resetZoom();cameraStage.setExpandAction(()->expandCamera());}if(cameraExpandBtn!=null){cameraExpandBtn.setText("⛶");cameraExpandBtn.setContentDescription(UiLanguage.tr("Развернуть видео на весь экран"));}if(cameraCard!=null)cameraCard.addView(cameraWrap,0,new LinearLayout.LayoutParams(-1,dp(240)));}'
if old_restore not in t:
    raise SystemExit("restoreCameraStage not found")
t = t.replace(old_restore, new_restore, 1)

old_close = "cameraStage=null;cameraCard=null;"
new_close = "cameraStage=null;cameraCard=null;cameraWrap=null;cameraExpandBtn=null;"
if old_close not in t:
    raise SystemExit("closeCamera cleanup not found")
t = t.replace(old_close, new_close, 1)

old_back = "@Override public void onBackPressed(){if(fullScreen){render();}else if(tab==1&&amsPanel){amsPanel=false;render();}else if(!modelMode.isEmpty()){if(finishDraft()){modelMode=\"\";render();}}else super.onBackPressed();}"
new_back = "@Override public void onBackPressed(){if(cameraFullDialog!=null){collapseCamera();}else if(fullScreen){render();}else if(tab==1&&amsPanel){amsPanel=false;render();}else if(!modelMode.isEmpty()){if(finishDraft()){modelMode=\"\";render();}}else super.onBackPressed();}"
if old_back not in t:
    raise SystemExit("onBackPressed not found")
t = t.replace(old_back, new_back, 1)

p.write_text(t, encoding="utf-8")
print("patched icon + syntax")

notes = Path(r"C:\Users\Админ\Documents\MobileSlicer\assets\update-notes.txt")
notes.write_text(
    "version=120\n"
    "title=Камера на весь экран · v0.120\n"
    "changes=\n"
    "• Кнопка «Камера» сразу открывает видео, без второго нажатия\n"
    "• На видео значок ⛶ — развернуть на весь экран\n"
    "• Щипок или двойное касание увеличивает картинку\n"
    "verify=\n"
    "• Печать → Камера: поток стартует сам\n"
    "• Значок ⛶ на видео → полный экран\n"
    "• Щипок увеличивает, ⛶ или Назад возвращает окно\n"
    "status=После проверки на Fold6 — рабочий Drive и GitHub.\n",
    encoding="utf-8",
)
print("notes updated")
