# -*- coding: utf-8 -*-
"""Real-user STL stress on Fold6: load, copy, scale, lift, arrange, multi-plate, gaps."""
import re, subprocess, time, os, json
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
apk = r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.118.apk"
fix = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\fixtures\stl")
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v118\real_user")
out.mkdir(parents=True, exist_ok=True)
log = []

def L(msg):
    print(msg, flush=True)
    log.append(msg)

def sh(*a, bin=False):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

def tap(xml, needle, nth=-1):
    hits = []
    for m in re.finditer(r'text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            hits.append((m.group(1), (int(m.group(2))+int(m.group(4)))//2, (int(m.group(3))+int(m.group(5)))//2))
    if not hits:
        L("MISS " + needle)
        return False
    i = nth if nth >= 0 else len(hits) - 1
    name, x, y = hits[i]
    sh("shell", "input", "tap", str(x), str(y))
    L(f"TAP {name[:50]} @{x},{y}")
    return True

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.3)
    sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")
    sh("shell", "svc", "power", "stayon", "true")

def save(name, xml=None):
    if xml is None:
        xml = dump()
    (out / f"{name}.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
    png = sh("exec-out", "screencap", "-p", bin=True)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    return xml

def nav_tab(xml, name):
    hits = []
    for m in re.finditer(rf'text="{re.escape(name)}"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits:
        return False
    hits.sort(key=lambda p: p[1])
    sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    return True

def dismiss(xml):
    for lab in ("ПОНЯТНО", "Понятно", "ОК", "OK", "Закрыть", "Отмена"):
        if lab in " ".join(texts(xml)) and tap(xml, lab):
            time.sleep(0.8)
            return True
    return False

def type_field(xml, needle, value):
    if not tap(xml, needle):
        return False
    time.sleep(0.3)
    for _ in range(20):
        sh("shell", "input", "keyevent", "67")
    sh("shell", "input", "text", str(value).replace(" ", "%s"))
    sh("shell", "input", "keyevent", "KEYCODE_BACK")
    time.sleep(0.4)
    return True

# --- prepare ---
wake()
L("INSTALL " + sh("install", "-r", apk)[-80:])
sh("shell", "mkdir", "-p", "/sdcard/Download/MobileSlicerQA")
for f in sorted(fix.glob("*.stl")):
    sh("push", str(f), f"/sdcard/Download/MobileSlicerQA/{f.name}")
    L("PUSH " + f.name)

sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.5)

# open via VIEW content document URI (primary:Download/...)
uri = "content://com.android.externalstorage.documents/document/primary%3ADownload%2FMobileSlicerQA%2Fcube20.stl"
cmd = [
    "shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity",
    "-a", "android.intent.action.VIEW",
    "-d", uri,
    "-t", "model/stl",
]
L("OPEN " + sh(*cmd)[:200])
time.sleep(5)
xml = dump()
for _ in range(4):
    if dismiss(xml):
        xml = dump()
    else:
        break
xml = save("01_after_open")
L("AFTER_OPEN " + str(texts(xml)[:30]))

# if still empty model, try SEND with file path via media store insert
if "не загружена" in " ".join(texts(xml)).lower() or "not loaded" in " ".join(texts(xml)).lower() or "Модель не загружена" in texts(xml):
    L("RETRY_FILE_PROVIDER")
    # grant and open via FileProvider-less path used by DocumentsUI
    sh("shell", "am", "start", "-a", "android.intent.action.VIEW",
       "-d", "file:///sdcard/Download/MobileSlicerQA/cube20.stl",
       "-t", "model/stl",
       "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(5)
    xml = save("01b_retry")
    L("RETRY " + str(texts(xml)[:30]))

# go Model tab
nav_tab(xml, "Модель") or nav_tab(xml, "Model")
time.sleep(1.5)
xml = save("02_model")

# If picker needed: ＋ open
joined = " ".join(texts(xml))
if "не загружена" in joined.lower() or "Модель не загружена" in texts(xml):
    L("NEED_MANUAL_PICKER_FLOW")
    # tap + or open
    for n in ("＋", "+", "Открыть", "файл", "STL"):
        if tap(xml, n):
            time.sleep(2)
            xml = dump()
            break
    # try navigate Downloads in DocumentsUI
    for n in ("Downloads", "Загрузки", "MobileSlicerQA", "cube20", "Show roots", "☰"):
        xml = dump()
        if tap(xml, n):
            time.sleep(1.2)
    xml = dump()
    tap(xml, "cube20")
    time.sleep(4)
    xml = save("02b_picked")

L("MODEL_STATE " + str(texts(xml)[:40]))

# Ensure H2C selected for arrange (needs canLocalSlice)
if "Anycubic" in " ".join(texts(xml)):
    tap(xml, "Anycubic") or tap(xml, "▾")
    time.sleep(1)
    xml = dump()
    tap(xml, "H2C")
    time.sleep(1)
    xml = dump()

results = {"loaded": False, "ops": [], "arrange": [], "plates": [], "issues": []}

if mesh_ok := (any("cube" in t.lower() or "20" in t for t in texts(xml)) or "Копии" in texts(xml) or "Размер" in texts(xml) or "Масштаб" in texts(xml)):
    results["loaded"] = True
else:
    # still try tools presence
    results["loaded"] = "Масштаб" in texts(xml) or "Размер" in texts(xml) or "Копии" in texts(xml)

# --- operations ---
def do_tool(label_variants, after_name):
    xml = dump()
    ok = False
    for lab in label_variants:
        if tap(xml, lab):
            ok = True
            break
    time.sleep(1.2)
    xml = save(after_name)
    results["ops"].append({"tool": label_variants[0], "ok": ok, "ui": texts(xml)[:25]})
    return xml

# Scale up a lot
xml = do_tool(["Масштаб", "Размер", "Scale"], "03_scale")
# try set X large - look for edit fields by tapping numbers
# enter large scale via fields if present
for val_label in ("X", "Y", "Z", "Ширина", "Длина"):
    xml = dump()
    # skip if not found
# Use copy tool
xml = do_tool(["Копии", "Copy"], "04_copies")
# confirm/save copies if button
for lab in ("Сохранить", "Готово", "ОК", "Применить", "Авторасстановка"):
    if lab in texts(xml):
        tap(xml, lab)
        time.sleep(1)
        xml = dump()

# More copies via copy again
xml = do_tool(["Копии", "Copy"], "05_copies2")
for lab in ("Сохранить", "Готово", "ОК", "Применить"):
    if lab in texts(xml):
        tap(xml, lab); time.sleep(1)

# Rotate
xml = do_tool(["Поворот", "Повор.", "Rotate"], "06_rotate")
# Move / lift - move Z if available
xml = do_tool(["Сдвиг", "Move", "Перемещение"], "07_move")

# Extras → Авторасстановка
xml = dump()
if tap(xml, "Ещё") or tap(xml, "More"):
    time.sleep(1)
    xml = save("08_extras")
if tap(xml, "Авторасстановка") or tap(xml, "Авторасстанов"):
    time.sleep(1)
    xml = save("09_arrange_dialog")
    # set gap 5
    # confirm Расставить
    if tap(xml, "Расставить") or tap(xml, "ОК"):
        time.sleep(8)
        xml = save("10_after_arrange")
        results["arrange"].append({"step": "first_arrange", "ui": texts(xml)[:40]})
        L("ARRANGE1 " + str(texts(xml)[:30]))

# Lift then arrange: use move Z then arrange
xml = dump()
nav_tab(xml, "Модель")
time.sleep(1)
xml = dump()
if tap(xml, "Сдвиг") or tap(xml, "Move"):
    time.sleep(1)
    xml = save("11_move_before_lift")
    # try to find Z field - type 30
    # dump edittexts via content-desc
    for m in re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        # third field often Z - tap last
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if len(edits) >= 3:
        m = edits[2]
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        sh("shell", "input", "tap", str(x), str(y))
        time.sleep(0.2)
        for _ in range(10):
            sh("shell", "input", "keyevent", "67")
        sh("shell", "input", "text", "25")
        sh("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(1)
        L("LIFTED_Z_25")
    xml = save("12_lifted")

xml = dump()
if tap(xml, "Ещё"):
    time.sleep(0.8)
if tap(xml, "Авторасстановка"):
    time.sleep(1)
    xml = dump()
    tap(xml, "Расставить")
    time.sleep(10)
    xml = save("13_arrange_after_lift")
    results["arrange"].append({"step": "after_lift", "ui": texts(xml)[:40]})
    L("ARRANGE_LIFT " + str(texts(xml)[:30]))

# Scale huge then arrange / distribute plates
xml = dump()
nav_tab(xml, "Модель"); time.sleep(1); xml = dump()
if tap(xml, "Масштаб") or tap(xml, "Размер"):
    time.sleep(1)
    xml = dump()
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if edits:
        m = edits[0]
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        sh("shell", "input", "tap", str(x), str(y))
        for _ in range(12):
            sh("shell", "input", "keyevent", "67")
        sh("shell", "input", "text", "300")
        sh("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(2)
        L("SCALED_X_300")
    xml = save("14_scaled_huge")

# bounds check
xml = dump()
if tap(xml, "Границы") or tap(xml, "Гран."):
    time.sleep(2)
    xml = save("15_bounds")
    results["ops"].append({"tool": "bounds", "ui": texts(xml)[:30]})
    # if autosuggest arrange
    if tap(xml, "Авторасстановка"):
        time.sleep(8)
        xml = save("16_bounds_arrange")

# Extras → По столам
xml = dump()
if tap(xml, "Ещё"):
    time.sleep(0.8)
if tap(xml, "По столам"):
    time.sleep(8)
    xml = save("17_distribute")
    results["plates"].append({"step": "distribute", "ui": texts(xml)[:40]})
    L("DISTRIBUTE " + str(texts(xml)[:35]))

# plate picker
xml = dump()
if tap(xml, "Стол "):
    time.sleep(1)
    xml = save("18_plate_picker")
    results["plates"].append({"step": "picker", "ui": texts(xml)[:40]})
    dismiss(xml)

# import more models - open second STL
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity",
   "-a", "android.intent.action.VIEW",
   "-d", "content://com.android.externalstorage.documents/document/primary%3ADownload%2FMobileSlicerQA%2Fcube40.stl",
   "-t", "model/stl")
time.sleep(4)
xml = dump()
# dialog add vs replace
if tap(xml, "Добавить на стол"):
    time.sleep(5)
elif tap(xml, "Заменить"):
    time.sleep(5)
xml = save("19_second_model")
L("SECOND " + str(texts(xml)[:30]))

# stack: move one up - select + move Z
xml = dump()
if tap(xml, "Ещё"):
    time.sleep(0.5)
if tap(xml, "Авторасстановка"):
    time.sleep(1)
    tap(xml, "Расставить")
    time.sleep(10)
    xml = save("20_arrange_two")
    results["arrange"].append({"step": "two_models", "ui": texts(xml)[:40]})

# Walk all main tabs like a user
for tab in ("Подготовка", "Нарезка", "Просмотр", "Печать", "Модель"):
    xml = dump()
    nav_tab(xml, tab)
    time.sleep(1.5)
    xml = save(f"21_tab_{tab}")
    L(f"TAB {tab}: " + str(texts(xml)[:20]))

# UX notes from observation
ux = {
    "tabs_observation": "5 вкладок: Модель / Подготовка / Нарезка / Просмотр / Печать. Для пользователя «Подготовка» и «Модель» частично пересекаются (устройства/AMS vs объекты). Кандидат: объединить Prep+Model или спрятать Prep за карточкой устройства.",
    "tools_observation": "Инструменты модели — сетка кнопок; на узком экране подписи урезаются (Повор./Гран.). «Ещё» прячет Авторасстановку/По столам — для пользователя это слишком глубоко.",
    "cards": "На Печать карточки состояния/AMS уже есть; на Модель инструменты больше как панель иконок, чем карточки сценариев (Разместить / Изменить / Экспорт).",
}
(out / "results.json").write_text(json.dumps({"results": results, "ux": ux, "log": log}, ensure_ascii=False, indent=2), encoding="utf-8")
(out / "run.log").write_text("\n".join(log), encoding="utf-8")
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
L("DONE")
print(json.dumps(results, ensure_ascii=False, indent=2))
