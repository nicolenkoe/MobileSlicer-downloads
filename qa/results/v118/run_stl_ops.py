# -*- coding: utf-8 -*-
"""Fold6 real-user ops on already-loadable MediaStore STL."""
import re, subprocess, time, os, json
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v118\real_user2")
out.mkdir(parents=True, exist_ok=True)
log = []
R = {"loaded": False, "ops": [], "arrange": [], "plates": [], "issues": [], "ux": []}

def L(m):
    print(m, flush=True); log.append(m)

def sh(*a, bin=False, retries=3):
    last = b"" if bin else ""
    for i in range(retries):
        r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        last = r.stdout if bin else r.stdout.decode("utf-8", "replace")
        if r.returncode == 0:
            return last
        L(f"ADB_RETRY {i+1} rc={r.returncode} {' '.join(a[:5])}")
        time.sleep(1.2 * (i + 1))
    return last

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def labs(xml):
    t = [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]
    d = [m.group(1) for m in re.finditer(r'content-desc="([^"]+)"', xml)]
    return t + d

def save(name, xml=None):
    if xml is None: xml = dump()
    (out / f"{name}.txt").write_text("\n".join(labs(xml)), encoding="utf-8")
    png = sh("exec-out", "screencap", "-p", bin=True)
    if isinstance(png, bytes):
        # fold multi-display warning
        i = png.find(b"\x89PNG")
        if i >= 0:
            (out / f"{name}.png").write_bytes(png[i:])
    return xml

def tap(xml, needle, nth=-1):
    hits = []
    for pat in (
        r'(?:text|content-desc)="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',
        r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*(?:text|content-desc)="([^"]*)"',
    ):
        for m in re.finditer(pat, xml):
            g = m.groups()
            if pat.startswith("bounds"):
                name, x1, y1, x2, y2 = g[4], *map(int, g[:4])
            else:
                name, x1, y1, x2, y2 = g[0], *map(int, g[1:])
            if needle in name:
                hits.append((name, (x1 + x2) // 2, (y1 + y2) // 2))
    if not hits:
        L("MISS " + needle); return False
    i = nth if nth >= 0 else -1
    name, x, y = hits[i]
    # avoid ＋ Стол when looking for open +
    if needle in ("＋", "+") and "Стол" in name:
        for h in hits:
            if "Стол" not in h[0] and "Открыть" in h[0] or (h[0] in ("＋", "+")):
                name, x, y = h; break
        else:
            # prefer topmost (smaller y)
            hits2 = [h for h in hits if "Стол" not in h[0]]
            if hits2:
                name, x, y = sorted(hits2, key=lambda h: h[2])[0]
    sh("shell", "input", "tap", str(x), str(y))
    L(f"TAP {name[:50]} @{x},{y}")
    return True

def nav(xml, name):
    hits = []
    for m in re.finditer(rf'text="{re.escape(name)}"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits: return False
    hits.sort(key=lambda p: p[1])
    sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    return True

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    sh("shell", "svc", "power", "stayon", "true")
    sh("shell", "cmd", "statusbar", "collapse")
    time.sleep(0.3)

def edits(xml):
    e = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if not e:
        e = list(re.finditer(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*class="android.widget.EditText"', xml))
    return e

def set_edit(xml, index, value):
    e = edits(xml)
    if index >= len(e):
        L(f"NO_EDIT {index}/{len(e)}"); return False
    m = e[index]
    x = (int(m.group(1))+int(m.group(3)))//2
    y = (int(m.group(2))+int(m.group(4)))//2
    sh("shell", "input", "tap", str(x), str(y)); time.sleep(0.2)
    for _ in range(12):
        sh("shell", "input", "keyevent", "67")
    sh("shell", "input", "text", str(value).replace(" ", "%s"))
    sh("shell", "input", "keyevent", "KEYCODE_BACK")
    time.sleep(0.4)
    return True

def confirm(xml):
    for lab in ("Сохранить", "Готово", "Применить", "ОК", "OK"):
        if any(lab in t for t in labs(xml)):
            if tap(xml, lab):
                time.sleep(2); return True
    return False

def media_id(path_sub):
    q = sh("shell", "sh", "-c", "content query --uri content://media/external/file --projection _id:_data")
    for line in q.splitlines():
        if path_sub in line and "_id=" in line:
            m = re.search(r"_id=(\d+)", line)
            if m: return m.group(1)
    return None

def open_stl(name):
    mid = media_id(name)
    if not mid:
        L("NO_MEDIA " + name); return False
    uri = f"content://media/external/file/{mid}"
    wake()
    sh("shell", "am", "force-stop", "ru.mobile.slicer"); time.sleep(0.4)
    outp = sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity",
              "-a", "android.intent.action.VIEW", "-d", uri, "-t", "model/stl",
              "--grant-read-uri-permission")
    L("OPEN " + name + " " + outp[:120].replace("\n", " "))
    time.sleep(4)
    xml = save("load_" + name.replace(".stl", ""))
    ok = name in " ".join(labs(xml)) or "мм" in " ".join(labs(xml))
    L("LOADED " + str(ok) + " " + str(labs(xml)[:20]))
    return ok

wake()
# ensure files scanned
for f in ("cube20.stl", "cube40.stl", "tower.stl", "bar120.stl", "plate80.stl"):
    sh("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
       "-d", f"file:///sdcard/Download/MobileSlicerQA/{f}")

if not open_stl("cube20.stl"):
    L("FAIL_LOAD"); 
else:
    R["loaded"] = True

xml = dump()
nav(xml, "Модель"); time.sleep(0.8); xml = save("A_model")

# 1) Scale up
if tap(xml, "Размер") or tap(xml, "Масштаб") or tap(xml, "Scale"):
    time.sleep(1); xml = save("B_scale")
    set_edit(xml, 0, "60")  # width mm-ish or scale factor depending UI
    xml = dump(); confirm(xml) or True
    time.sleep(2); xml = save("B_scale_done")
    R["ops"].append({"op": "scale", "ui": labs(xml)[:25]})

# 2) Copies
xml = dump()
if tap(xml, "Копии") or tap(xml, "Copy"):
    time.sleep(1); xml = save("C_copies")
    set_edit(xml, 0, "4")
    xml = dump()
    # maybe also rows/gap
    if len(edits(xml)) >= 2:
        set_edit(xml, 1, "2")
    xml = dump(); confirm(xml)
    time.sleep(3); xml = save("C_copies_done")
    R["ops"].append({"op": "copies", "ui": labs(xml)[:25]})

# 3) Rotate
xml = dump()
if tap(xml, "Повор") or tap(xml, "Поворот") or tap(xml, "Rotate"):
    time.sleep(1); xml = save("D_rotate")
    if edits(xml):
        set_edit(xml, 0, "45")
    xml = dump(); confirm(xml)
    time.sleep(2); xml = save("D_rotate_done")
    R["ops"].append({"op": "rotate", "ui": labs(xml)[:25]})

# 4) Lift Z then arrange
xml = dump()
if tap(xml, "Сдвиг") or tap(xml, "Move"):
    time.sleep(1); xml = save("E_move")
    e = edits(xml)
    if len(e) >= 3:
        set_edit(xml, 2, "25")
    elif e:
        set_edit(xml, len(e) - 1, "25")
    xml = dump(); confirm(xml)
    time.sleep(2); xml = save("E_lift_done")
    R["ops"].append({"op": "lift", "ui": labs(xml)[:25]})

# Arrange
xml = dump()
if tap(xml, "Ещё") or tap(xml, "More"):
    time.sleep(0.8); xml = save("F_more")
if tap(xml, "Авторасстановка") or tap(xml, "Авторасстанов"):
    time.sleep(1); xml = save("F_arrange_dlg")
    tap(xml, "Расставить") or tap(xml, "ОК") or tap(dump(), "Расставить")
    time.sleep(10); xml = save("F_arrange_done")
    R["arrange"].append({"step": "after_lift", "ui": labs(xml)[:40]})
    L("ARRANGE1 " + str(labs(xml)[:30]))

# 5) Scale huge → arrange → plates
xml = dump(); nav(xml, "Модель"); time.sleep(0.6); xml = dump()
if tap(xml, "Размер") or tap(xml, "Масштаб"):
    time.sleep(1); xml = save("G_huge")
    # set all dims large
    e = edits(xml)
    for i in range(min(3, len(e))):
        set_edit(dump(), i, "180")
    xml = dump(); confirm(xml)
    time.sleep(3); xml = save("G_huge_done")
xml = dump()
if tap(xml, "Ещё"):
    time.sleep(0.6)
if tap(dump(), "Авторасстановка") or tap(dump(), "Авторасстанов"):
    time.sleep(1)
    tap(dump(), "Расставить") or tap(dump(), "ОК")
    time.sleep(12); xml = save("G_overflow_arrange")
    R["arrange"].append({"step": "overflow", "ui": labs(xml)[:50]})
    plates = [t for t in labs(xml) if "Стол" in t or "Plate" in t]
    R["plates"] = plates
    L("PLATES " + str(plates))
    L("OVERFLOW " + str(labs(xml)[:35]))

# 6) Stack overlap then arrange
xml = dump(); nav(xml, "Модель"); time.sleep(0.5); xml = dump()
if tap(xml, "Сдвиг"):
    time.sleep(1); xml = save("H_stack")
    e = edits(xml)
    if len(e) >= 2:
        set_edit(xml, 0, "0"); set_edit(dump(), 1, "0")
    xml = dump(); confirm(xml); time.sleep(2)
xml = dump()
if tap(xml, "Ещё"):
    time.sleep(0.5)
if tap(dump(), "Авторасстановка"):
    time.sleep(1); tap(dump(), "Расставить") or tap(dump(), "ОК")
    time.sleep(10); xml = save("H_after_overlap")
    R["arrange"].append({"step": "overlap", "ui": labs(xml)[:40]})
    L("OVERLAP " + str(labs(xml)[:30]))

# 7) Add second model via + then media SEND/append — open picker hard; use replace with tower via VIEW append dialog
# Tap open (content-desc), choose Добавить на стол, pick via media? Picker still hard.
# Instead VIEW tower as new session then note; try + → Добавить
xml = dump()
# content-desc Открыть модель
if tap(xml, "Открыть модель"):
    time.sleep(1.2); xml = save("I_open_dlg")
    if tap(xml, "Добавить на стол") or tap(xml, "Добавить"):
        time.sleep(1.5)
        # leave picker — open tower via separate load into new activity won't append
        sh("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(0.5)
        sh("shell", "input", "keyevent", "KEYCODE_BACK"); time.sleep(0.5)
# append by loading second file through temporary: use Documents search
# Skip if blocked; record issue
R["issues"].append("append_via_picker_flaky_on_samsung_documentsui")

# UX tabs snapshot
for name in ("Модель", "Подготовка", "Нарезка", "Просмотр", "Печать"):
    xml = dump()
    if nav(xml, name):
        time.sleep(0.9); xml = save("UX_" + name)
        sample = labs(xml)[:30]
        R["ux"].append({"tab": name, "sample": sample})
        # card-ish markers
        cards = [t for t in sample if "▾" in t or "›" in t or "·" in t]
        R["ux"][-1]["cardish"] = cards[:15]
        L(f"UX {name}: {sample[:10]}")

sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
(out / "ops_results.json").write_text(json.dumps(R, ensure_ascii=False, indent=2), encoding="utf-8")
(out / "ops_run.log").write_text("\n".join(log), encoding="utf-8")
L("DONE " + json.dumps({k: R[k] if k != "ux" else len(R[k]) for k in R}, ensure_ascii=False))
