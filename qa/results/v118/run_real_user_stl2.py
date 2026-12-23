# -*- coding: utf-8 -*-
"""Real-user STL stress on Fold6 — wake screen, grant URI, retry on flaky AV/UI."""
import re, subprocess, time, os, json
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
apk = r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.118.apk"
fix = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\fixtures\stl")
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v118\real_user2")
out.mkdir(parents=True, exist_ok=True)
log = []

def L(msg):
    print(msg, flush=True)
    log.append(msg)

def sh(*a, bin=False, retries=3):
    last = b"" if bin else ""
    for attempt in range(1, retries + 1):
        r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        last = r.stdout if bin else r.stdout.decode("utf-8", "replace")
        if r.returncode == 0:
            return last
        L(f"RETRY_ADB attempt={attempt} rc={r.returncode} cmd={' '.join(a[:4])}")
        time.sleep(1.5 * attempt)
    return last

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

def desc(xml):
    return [m.group(1) for m in re.finditer(r'content-desc="([^"]+)"', xml)]

def all_labels(xml):
    return texts(xml) + desc(xml)

def tap_text(xml, needle, nth=-1):
    hits = []
    for m in re.finditer(r'(?:text|content-desc)="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            hits.append((m.group(1), (int(m.group(2))+int(m.group(4)))//2, (int(m.group(3))+int(m.group(5)))//2))
    # also bounds before text
    for m in re.finditer(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*(?:text|content-desc)="([^"]*)"', xml):
        if needle in m.group(5):
            hits.append((m.group(5), (int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits:
        L("MISS " + needle)
        return False
    i = nth if nth >= 0 else len(hits) - 1
    name, x, y = hits[i]
    sh("shell", "input", "tap", str(x), str(y))
    L(f"TAP {name[:60]} @{x},{y}")
    return True

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.4)
    sh("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(0.3)
    # swipe up unlock if needed
    sh("shell", "input", "swipe", "900", "2000", "900", "600", "250")
    sh("shell", "svc", "power", "stayon", "true")
    # collapse notification shade
    sh("shell", "cmd", "statusbar", "collapse")
    time.sleep(0.3)

def save(name, xml=None):
    if xml is None:
        xml = dump()
    (out / f"{name}.txt").write_text("\n".join(all_labels(xml)), encoding="utf-8")
    png = sh("exec-out", "screencap", "-p", bin=True)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    return xml

def nav_tab(xml, name):
    hits = []
    for m in re.finditer(rf'text="{re.escape(name)}"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    for m in re.finditer(rf'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*text="{re.escape(name)}"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits:
        return False
    hits.sort(key=lambda p: p[1])
    sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    L(f"TAB {name}")
    return True

def dismiss(xml):
    joined = " ".join(all_labels(xml))
    for lab in ("ПОНЯТНО", "Понятно", "Close app", "Wait", "ОК", "OK", "Закрыть", "Отмена", "Пропустить"):
        if lab in joined and tap_text(xml, lab):
            time.sleep(0.8)
            return True
    return False

def model_loaded(xml):
    labs = all_labels(xml)
    joined = " ".join(labs).lower()
    if "не загружена" in joined or "not loaded" in joined:
        return False
    markers = ("Масштаб", "Scale", "Копии", "Copy", "Поворот", "Rotate", "Сдвиг", "cube20", "cube40", "tower", "plate80", "bar120")
    return any(m in labs or m.lower() in joined for m in markers)

# --- prepare ---
wake()
inst = sh("install", "-r", apk)
L("INSTALL " + inst[-120:].replace("\n", " "))
if "Success" not in inst and "Performing" not in inst:
    L("INSTALL_RETRY")
    time.sleep(2)
    L("INSTALL2 " + sh("install", "-r", apk)[-120:].replace("\n", " "))

sh("shell", "mkdir", "-p", "/sdcard/Download/MobileSlicerQA")
for f in sorted(fix.glob("*.stl")):
    sh("push", str(f), f"/sdcard/Download/MobileSlicerQA/{f.name}")
    L("PUSH " + f.name)

sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.6)
wake()

# Prefer MediaStore content URI with grant
media = sh(
    "shell", "content", "insert",
    "--uri", "content://media/external/file",
    "--bind", "_data:s:/sdcard/Download/MobileSlicerQA/cube20.stl",
    "--bind", "mime_type:s:model/stl",
)
L("MEDIA_INSERT " + media.strip()[:200])
# scan media
sh("shell", "am", "broadcast", "-a", "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
   "-d", "file:///sdcard/Download/MobileSlicerQA/cube20.stl")

uri_doc = "content://com.android.externalstorage.documents/document/primary%3ADownload%2FMobileSlicerQA%2Fcube20.stl"
opened = False
for attempt, (action, uri, flags) in enumerate([
    ("VIEW", uri_doc, ["--grant-read-uri-permission"]),
    ("VIEW", "file:///sdcard/Download/MobileSlicerQA/cube20.stl", []),
    ("SEND", uri_doc, ["--grant-read-uri-permission", "--eu", "android.intent.extra.STREAM", uri_doc]),
], 1):
    wake()
    cmd = ["shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity",
           "-a", f"android.intent.action.{action}", "-t", "model/stl", "-d", uri] + flags
    if action == "SEND":
        cmd = ["shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity",
               "-a", "android.intent.action.SEND", "-t", "model/stl",
               "--eu", "android.intent.extra.STREAM", uri, "--grant-read-uri-permission"]
    L(f"OPEN_TRY{attempt} " + sh(*cmd)[:180].replace("\n", " "))
    time.sleep(4)
    xml = dump()
    for _ in range(5):
        if dismiss(xml):
            xml = dump()
        else:
            break
    xml = save(f"01_open_try{attempt}")
    L(f"UI_TRY{attempt} " + str(all_labels(xml)[:25]))
    if model_loaded(xml) or ("Модель" in all_labels(xml) and "не загружена" not in " ".join(all_labels(xml)).lower()):
        # check after going to model tab
        nav_tab(xml, "Модель") or nav_tab(xml, "Model")
        time.sleep(1.2)
        xml = save(f"01b_model_try{attempt}")
        if model_loaded(xml):
            opened = True
            L(f"LOADED_VIA_TRY{attempt}")
            break

if not opened:
    L("FALLBACK_PICKER")
    wake()
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(3)
    xml = dump()
    for _ in range(4):
        if dismiss(xml):
            xml = dump()
        else:
            break
    nav_tab(xml, "Модель") or nav_tab(xml, "Model")
    time.sleep(1)
    xml = save("02_empty_model")
    for n in ("＋", "+", "Открыть", "Open"):
        if tap_text(xml, n):
            time.sleep(1.5)
            xml = dump()
            break
    # dialog Добавить/Заменить
    for n in ("Заменить текущую модель", "Заменить", "Добавить на стол"):
        if tap_text(xml, n):
            time.sleep(1.5)
            xml = dump()
            break
    for n in ("Downloads", "Загрузки", "Recent", "Недавние", "MobileSlicerQA", "Show roots", "☰", "cube20"):
        xml = dump()
        if tap_text(xml, n):
            time.sleep(1.0)
    xml = dump()
    tap_text(xml, "cube20")
    time.sleep(4)
    xml = save("02b_picked")
    opened = model_loaded(xml)
    L("PICKER_LOADED " + str(opened))

results = {"loaded": opened, "ops": [], "arrange": [], "plates": [], "issues": [], "tabs_ux": []}
xml = save("03_loaded_state")
L("STATE " + str(all_labels(xml)[:40]))

def do_tool(labels, shot):
    xml = dump()
    ok = False
    for lab in labels:
        if tap_text(xml, lab):
            ok = True
            break
    time.sleep(1.2)
    xml = save(shot)
    results["ops"].append({"tool": labels[0], "ok": ok, "ui": all_labels(xml)[:30]})
    return xml

if opened or model_loaded(dump()):
    results["loaded"] = True
    # Scale
    xml = do_tool(["Масштаб", "Размер", "Scale"], "10_scale")
    # bump values if edittexts
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if not edits:
        edits = list(re.finditer(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*class="android.widget.EditText"', xml))
    if edits:
        m = edits[0]
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        sh("shell", "input", "tap", str(x), str(y))
        time.sleep(0.2)
        for _ in range(8):
            sh("shell", "input", "keyevent", "67")
        sh("shell", "input", "text", "250")
        sh("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(0.8)
        xml = save("10b_scale_250")
    for lab in ("Сохранить", "Готово", "Применить", "ОК"):
        if lab in all_labels(xml) and tap_text(xml, lab):
            time.sleep(2)
            break

    # Copies x2
    for i, shot in enumerate(("11_copies", "12_copies2"), 1):
        xml = do_tool(["Копии", "Copy"], shot)
        edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
        if edits:
            m = edits[0]
            x = (int(m.group(1))+int(m.group(3)))//2
            y = (int(m.group(2))+int(m.group(4)))//2
            sh("shell", "input", "tap", str(x), str(y))
            for _ in range(6):
                sh("shell", "input", "keyevent", "67")
            sh("shell", "input", "text", "3")
            sh("shell", "input", "keyevent", "KEYCODE_BACK")
            time.sleep(0.5)
        for lab in ("Сохранить", "Готово", "Применить", "ОК", "Авторасстановка"):
            xml = dump()
            if lab in all_labels(xml) and tap_text(xml, lab):
                time.sleep(2.5 if "Авто" in lab else 1.2)
                xml = save(f"{shot}_done")
                break

    xml = do_tool(["Поворот", "Повор.", "Rotate"], "13_rotate")
    for lab in ("Сохранить", "Готово", "Применить", "ОК"):
        if lab in all_labels(xml) and tap_text(xml, lab):
            time.sleep(1.5)
            break

    # Lift (move Z)
    xml = do_tool(["Сдвиг", "Move", "Перемещение"], "14_move")
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if len(edits) >= 3:
        m = edits[2]
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        sh("shell", "input", "tap", str(x), str(y))
        for _ in range(8):
            sh("shell", "input", "keyevent", "67")
        sh("shell", "input", "text", "40")
        sh("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(0.5)
        xml = save("14b_lift_z40")
    for lab in ("Сохранить", "Готово", "Применить", "ОК"):
        if lab in all_labels(xml) and tap_text(xml, lab):
            time.sleep(2)
            break

    # Arrange after lift
    xml = dump()
    if tap_text(xml, "Ещё") or tap_text(xml, "More"):
        time.sleep(1)
        xml = save("15_more")
    if tap_text(xml, "Авторасстановка") or tap_text(xml, "Авторасстанов") or tap_text(xml, "Arrange"):
        time.sleep(1)
        xml = save("16_arrange_dlg")
        if tap_text(xml, "Расставить") or tap_text(xml, "ОК") or tap_text(xml, "Arrange"):
            time.sleep(10)
            xml = save("17_after_arrange")
            results["arrange"].append({"step": "after_lift", "ui": all_labels(xml)[:50]})
            L("ARRANGE " + str(all_labels(xml)[:35]))

    # Scale huge so they don't fit → arrange → multi plate
    xml = dump()
    nav_tab(xml, "Модель") or nav_tab(xml, "Model")
    time.sleep(1)
    xml = do_tool(["Масштаб", "Размер", "Scale"], "18_scale_huge")
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if edits:
        m = edits[0]
        x = (int(m.group(1))+int(m.group(3)))//2
        y = (int(m.group(2))+int(m.group(4)))//2
        sh("shell", "input", "tap", str(x), str(y))
        for _ in range(10):
            sh("shell", "input", "keyevent", "67")
        sh("shell", "input", "text", "800")
        sh("shell", "input", "keyevent", "KEYCODE_BACK")
        time.sleep(0.5)
        xml = save("18b_scale_800")
    for lab in ("Сохранить", "Готово", "Применить", "ОК"):
        if lab in all_labels(xml) and tap_text(xml, lab):
            time.sleep(3)
            break
    xml = dump()
    if tap_text(xml, "Ещё") or tap_text(xml, "More"):
        time.sleep(0.8)
    if tap_text(xml, "Авторасстановка") or tap_text(xml, "Авторасстанов"):
        time.sleep(1)
        if tap_text(dump(), "Расставить") or tap_text(dump(), "ОК"):
            time.sleep(12)
            xml = save("19_arrange_overflow")
            results["arrange"].append({"step": "overflow", "ui": all_labels(xml)[:50]})
            L("OVERFLOW " + str(all_labels(xml)[:40]))

    # plates
    xml = dump()
    plates = [t for t in all_labels(xml) if "Plate" in t or "Стол" in t or "plate" in t.lower()]
    results["plates"] = plates
    L("PLATES " + str(plates))

    # stack overlap: move one over another then arrange
    xml = dump()
    nav_tab(xml, "Модель") or nav_tab(xml, "Model")
    time.sleep(0.8)
    xml = do_tool(["Сдвиг", "Move"], "20_overlap_move")
    edits = list(re.finditer(r'class="android.widget.EditText"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml))
    if len(edits) >= 2:
        for idx, val in ((0, "0"), (1, "0")):
            if idx < len(edits):
                m = edits[idx]
                x = (int(m.group(1))+int(m.group(3)))//2
                y = (int(m.group(2))+int(m.group(4)))//2
                sh("shell", "input", "tap", str(x), str(y))
                for _ in range(8):
                    sh("shell", "input", "keyevent", "67")
                sh("shell", "input", "text", val)
                sh("shell", "input", "keyevent", "KEYCODE_BACK")
                time.sleep(0.3)
        xml = save("20b_stacked")
    for lab in ("Сохранить", "Готово", "Применить", "ОК"):
        if lab in all_labels(xml) and tap_text(xml, lab):
            time.sleep(2)
            break
    xml = dump()
    if tap_text(xml, "Ещё") or tap_text(xml, "Авторасстановка"):
        time.sleep(0.8)
    if tap_text(dump(), "Авторасстановка") or tap_text(dump(), "Расставить"):
        time.sleep(1)
        tap_text(dump(), "Расставить") or tap_text(dump(), "ОК")
        time.sleep(10)
        xml = save("21_arrange_after_overlap")
        results["arrange"].append({"step": "after_overlap", "ui": all_labels(xml)[:50]})
        L("AFTER_OVERLAP " + str(all_labels(xml)[:35]))

    # append second model
    xml = dump()
    for n in ("＋", "+"):
        if tap_text(xml, n):
            time.sleep(1)
            break
    if tap_text(dump(), "Добавить на стол") or tap_text(dump(), "Добавить"):
        time.sleep(1.5)
        for n in ("Downloads", "Загрузки", "MobileSlicerQA", "tower", "cube40"):
            xml = dump()
            if tap_text(xml, n):
                time.sleep(1)
        tap_text(dump(), "tower") or tap_text(dump(), "cube40")
        time.sleep(5)
        xml = save("22_second_model")
        L("SECOND " + str(all_labels(xml)[:30]))

# Tab UX notes
for name in ("Подготовка", "Prep.", "Нарезка", "Slice", "Просмотр", "Preview", "Печать", "Print", "Модель", "Model"):
    xml = dump()
    if nav_tab(xml, name):
        time.sleep(1)
        xml = save(f"tab_{name}")
        labs = all_labels(xml)[:40]
        results["tabs_ux"].append({"tab": name, "sample": labs})
        L(f"TABUX {name}: {labs[:12]}")

# sleep screen
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")

(out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
(out / "run.log").write_text("\n".join(log), encoding="utf-8")
L("DONE loaded=" + str(results["loaded"]))
print(json.dumps(results, ensure_ascii=False)[:1500], flush=True)
