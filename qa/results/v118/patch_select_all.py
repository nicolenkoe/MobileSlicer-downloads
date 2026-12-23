# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\Users\Админ\Documents\MobileSlicer\src\ru\mobile\slicer\MainActivity.java")
t = p.read_text(encoding="utf-8")

old_choice = (
    'if(objectLengths.length>1){LinearLayout choice=row();details.addView(choice);'
    'smallAction(choice,selectionLabel()+" ▾",GREEN,()->chooseObject());'
    'smallAction(choice,selectionEditing?"Готово":"Выбор",selectionEditing?GREEN:WHITE,()->{'
    'if(!finishDraft())return;modelMode="";if(selectionEditing){selectionEditing=false;copyGroupSelection=multiSelect;}'
    'else{selectionEditing=true;copyGroupSelection=false;if(!multiSelect){multiSelect=true;selectedObjects.clear();'
    'selectedObjects.add(selectedObject);}}render();});}'
)

new_choice = (
    'if(objectLengths.length>1){LinearLayout choice=row();details.addView(choice);'
    'smallAction(choice,selectionLabel()+" ▾",GREEN,()->chooseObject());'
    'boolean allOn=selectedIds().length==objectLengths.length;'
    'smallAction(choice,"Все",allOn?GREEN:WHITE,()->{if(!finishDraft())return;selectAllObjects();});'
    'smallAction(choice,selectionEditing?"Готово":"Выбор",selectionEditing?GREEN:WHITE,()->{'
    'if(!finishDraft())return;modelMode="";if(selectionEditing){selectionEditing=false;copyGroupSelection=multiSelect;}'
    'else{selectionEditing=true;copyGroupSelection=false;if(!multiSelect){multiSelect=true;selectedObjects.clear();'
    'selectedObjects.add(selectedObject);}}render();});}'
)

if old_choice not in t:
    raise SystemExit("choice row not found")
t = t.replace(old_choice, new_choice, 1)

old_tools = (
    'case "orient":if(!finishDraft())return;modelMode="";editSelected(5,0,0,0);break;'
    'case "arrange":if(!finishDraft())return;modelMode="";'
    'if(canLocalSlice(printer))requestArrangement();'
    'else UiLanguage.toast(this,"Профиль стола пока не поддержан",Toast.LENGTH_SHORT).show();break;'
)

new_tools = (
    'case "orient":if(!finishDraft())return;modelMode="";runForSelectionScope(()->editSelected(5,0,0,0));break;'
    'case "arrange":if(!finishDraft())return;modelMode="";'
    'if(canLocalSlice(printer))runForSelectionScope(this::requestArrangement);'
    'else UiLanguage.toast(this,"Профиль стола пока не поддержан",Toast.LENGTH_SHORT).show();break;'
)

if old_tools not in t:
    raise SystemExit("orient/arrange cases not found")
t = t.replace(old_tools, new_tools, 1)

start = t.find("void chooseObject()")
end = t.find("void selectObject(", start)
if start < 0 or end < 0:
    raise SystemExit("chooseObject block missing")

new_choose = (
    "void chooseObject(){if(objectLengths.length<=1){return;}String[] labels=new String[objectLengths.length];"
    'for(int i=0;i<labels.length;i++)labels[i]="Объект "+(i+1);boolean[] checked=new boolean[labels.length];'
    "if(multiSelect){for(int i=0;i<checked.length;i++)checked[i]=selectedObjects.contains(i);}"
    "else if(selectedObject>=0&&selectedObject<checked.length)checked[selectedObject]=true;"
    'new UiLanguage.Builder(this).setTitle(UiLanguage.tr("Выбрать объекты")).setMultiChoiceItems(labels,checked,(d,n,on)->checked[n]=on)'
    '.setNeutralButton("Все",(d,w)->{if(!finishDraft())return;selectAllObjects();})'
    '.setPositiveButton("Готово",(d,w)->{if(!finishDraft())return;modelMode="";selectionEditing=false;copyGroupSelection=true;multiSelect=true;selectedObjects.clear();'
    "for(int i=0;i<checked.length;i++)if(checked[i])selectedObjects.add(i);"
    "if(selectedObjects.isEmpty())selectedObjects.add(Math.max(0,Math.min(selectedObject,objectLengths.length-1)));"
    "selectedObject=selectedObjects.iterator().next();render();}).setNegativeButton(\"Отмена\",null).show();}\n"
    " void selectAllObjects(){if(mesh==null||objectLengths.length==0||!finishDraft())return;modelMode=\"\";"
    "multiSelect=objectLengths.length>1;copyGroupSelection=multiSelect;selectionEditing=false;selectedObjects.clear();"
    "if(multiSelect){for(int i=0;i<objectLengths.length;i++)selectedObjects.add(i);selectedObject=0;}"
    "clearDraft();if(fullScreen&&viewport!=null)viewport.invalidate();else render();}\n"
    " void runForSelectionScope(Runnable action){if(mesh==null||action==null)return;"
    "if(objectLengths.length<=1||selectedIds().length==objectLengths.length){action.run();return;}"
    'new UiLanguage.Builder(this).setTitle(UiLanguage.tr("К каким объектам применить?"))'
    '.setMessage(UiLanguage.tr("Сейчас выбран"+(selectedIds().length==1?(" объект "+(selectedObject+1)):("о "+selectedIds().length+" из "+objectLengths.length))+". Можно применить ко всем на столе сразу."))'
    '.setNegativeButton("Отмена",null)'
    '.setNeutralButton("Только выбранные",(d,w)->action.run())'
    '.setPositiveButton("Все объекты",(d,w)->{selectAllObjects();action.run();}).show();}\n '
)

t = t[:start] + new_choose + t[end:]

old_aw = (
    "void arrangeWholePlate(){if(!finishDraft()||mesh==null)return;modelMode=\"\";"
    "multiSelect=objectLengths.length>1;copyGroupSelection=multiSelect;selectionEditing=false;selectedObjects.clear();"
    "if(multiSelect)for(int i=0;i<objectLengths.length;i++)selectedObjects.add(i);arrangeDialog();}"
)
new_aw = "void arrangeWholePlate(){if(mesh==null)return;selectAllObjects();arrangeDialog();}"
if old_aw not in t:
    raise SystemExit("arrangeWholePlate not found")
t = t.replace(old_aw, new_aw, 1)

p.write_text(t, encoding="utf-8")
print("MainActivity patched OK")

bp = Path(r"C:\Users\Админ\Documents\MobileSlicer\build-apk.sh")
b = bp.read_text(encoding="utf-8")
b2 = b.replace("v118", "v119").replace("0.118", "0.119").replace('versionCode="118"', 'versionCode="119"')
# sed line still references 23 -> 119?
if "0.119" not in b2 or "v119" not in b2:
    raise SystemExit("version bump failed: " + b2.splitlines()[9])
bp.write_text(b2, encoding="utf-8")
Path(r"C:\Users\Админ\Documents\MobileSlicer\VERSION.txt").write_text("v0.119\n", encoding="utf-8")
print("version -> 0.119")
for i, line in enumerate(bp.read_text(encoding="utf-8").splitlines()[8:12], start=9):
    print(f"{i}:{line}")
