# -*- coding: utf-8 -*-
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera")
out.mkdir(parents=True, exist_ok=True)

raw = Path(os.path.expandvars(r"%APPDATA%\BambuStudio\BambuStudio.conf")).read_text(encoding="utf-8", errors="replace")
h2c_sn = "31B8BP612400429"
h2c_code = re.search(r'"31B8BP612400429"\s*:\s*"([^"]+)"', raw).group(1)
print("CODE_OK", len(h2c_code))

def sh(*a, bin=False):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

def tap_text(xml, needle, index=0):
    hits = []
    for m in re.finditer(r'text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            x = (int(m.group(2)) + int(m.group(4))) // 2
            y = (int(m.group(3)) + int(m.group(5))) // 2
            hits.append((m.group(1), x, y))
    if not hits:
        # reverse attr order
        for m in re.finditer(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*text="([^"]*)"', xml):
            if needle in m.group(5):
                x = (int(m.group(1)) + int(m.group(3))) // 2
                y = (int(m.group(2)) + int(m.group(4))) // 2
                hits.append((m.group(5), x, y))
    if not hits:
        print("MISS", needle)
        return False
    t, x, y = hits[min(index, len(hits) - 1)]
    sh("shell", "input", "tap", str(x), str(y))
    print("TAP", t, x, y)
    return True

def edits(xml):
    res = []
    for m in re.finditer(r'<node [^>]*class="[^"]*EditText[^"]*"[^>]*>', xml):
        tag = m.group(0)
        def attr(n):
            mm = re.search(n + r'="([^"]*)"', tag)
            return mm.group(1) if mm else ""
        b = attr("bounds")
        mm = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not mm:
            continue
        x1,y1,x2,y2 = map(int, mm.groups())
        res.append({"text": attr("text"), "hint": attr("content-desc"), "x": (x1+x2)//2, "y": (y1+y2)//2, "y1": y1})
    # also nodes with EditText later in attrs
    for m in re.finditer(r'<node [^>]+>', xml):
        tag = m.group(0)
        if "EditText" not in tag:
            continue
        def attr(n):
            mm = re.search(n + r'="([^"]*)"', tag)
            return mm.group(1) if mm else ""
        b = attr("bounds")
        mm = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not mm:
            continue
        x1,y1,x2,y2 = map(int, mm.groups())
        item = {"text": attr("text"), "hint": attr("content-desc"), "x": (x1+x2)//2, "y": (y1+y2)//2, "y1": y1}
        if item not in res:
            res.append(item)
    return sorted(res, key=lambda e: e["y1"])

def shot(name):
    data = sh("exec-out", "screencap", "-p", bin=True)
    (out / name).write_bytes(data)
    print("SHOT", name, len(data))

def type_code(code):
    # Use KEYCODE for hex digits more reliably
    sh("shell", "input", "text", code)

# Fresh start
sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
sh("shell", "wm", "dismiss-keyguard")
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.8)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2.5)
xml = dump()
print("START", texts(xml)[:20])
shot("30_start.png")

# Close leftover dialogs
for _ in range(3):
    if "ОТМЕНА" in texts(xml) or "Отмена" in texts(xml):
        tap_text(xml, "ОТМЕНА") or tap_text(xml, "Отмена")
        time.sleep(0.8)
        xml = dump()
    elif "Закрыть" in texts(xml):
        tap_text(xml, "Закрыть")
        time.sleep(0.8)
        xml = dump()
    else:
        break

# Print tab (bottom nav — last Печать)
if not tap_text(xml, "Печать", index=-1 if False else 0):
    # try last match manually
    pass
# Prefer bottom navigation: highest Y among Печать
hits = []
for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
if hits:
    hits.sort(key=lambda p: p[1])
    x,y = hits[-1]
    sh("shell", "input", "tap", str(x), str(y))
    print("TAP_NAV_PRINT", x, y)
time.sleep(2)
xml = dump()
print("PRINT", texts(xml)[:30])
shot("31_print.png")

# If already connected, skip to camera
joined = " ".join(texts(xml))
if "Камера" in texts(xml) and "Подключить по Wi" not in joined and "Состояние не получено" not in joined:
    print("MAYBE_CONNECTED")
elif "Подключить по Wi" in joined or "Подключить по Wi‑Fi" in texts(xml) or any("Подключить" in t for t in texts(xml)):
    tap_text(xml, "Подключить по Wi") or tap_text(xml, "Подключить")
    time.sleep(1.5)
    xml = dump()
    print("WIFI", texts(xml)[:25])
    tap_text(xml, "Найти по Wi")
    time.sleep(8)
    xml = dump()
    print("DISC", [t for t in texts(xml) if "Bambu" in t or "Найдено" in t][:6])
    # Tap H2C line
    if not tap_text(xml, "H2C"):
        tap_text(xml, "192.168.3.224") or tap_text(xml, "31B8BP")
    time.sleep(1.5)
    xml = dump()
    print("AFTER_PICK", texts(xml)[:25])
    eds = edits(xml)
    print("EDITS", eds)
    # Fill code into last EditText (access code)
    if eds:
        e = eds[-1]
        sh("shell", "input", "tap", str(e["x"]), str(e["y"]))
        time.sleep(0.2)
        # clear
        for _ in range(20):
            sh("shell", "input", "keyevent", "67")  # DEL
        type_code(h2c_code)
        print("TYPED")
    time.sleep(0.5)
    xml = dump()
    tap_text(xml, "ПОДКЛЮЧИТЬСЯ") or tap_text(xml, "Подключиться")
    time.sleep(15)
    xml = dump()
    print("CONNECTED_UI", texts(xml)[:40])
    shot("32_connected.png")

# Camera flow
xml = dump()
if tap_text(xml, "Камера"):
    time.sleep(2)
    xml = dump()
    print("CAM", texts(xml)[:40])
    shot("33_camera.png")
    if tap_text(xml, "Смотреть"):
        time.sleep(15)
        xml = dump()
        print("WATCH", texts(xml)[:40])
        shot("34_watch.png")
    if tap_text(xml, "Обновить"):
        time.sleep(12)
        xml = dump()
        print("REF", texts(xml)[:40])
        shot("35_refresh.png")
        if tap_text(xml, "Смотреть"):
            time.sleep(15)
            xml = dump()
            print("WATCH2", texts(xml)[:40])
            shot("36_watch2.png")

sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
print("SCREEN_OFF")
