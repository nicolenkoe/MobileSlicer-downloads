# -*- coding: utf-8 -*-
import re, subprocess, time, os

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera"
os.makedirs(out, exist_ok=True)

def sh(*a, bin=False, check=True):
    p = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    raw = p.stdout
    if check and p.returncode != 0:
        print("CMD_FAIL", a, raw[:200])
    return raw if bin else raw.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]{1,})"', xml)]

def nodes(xml):
    res = []
    for m in re.finditer(r"<node [^>]+>", xml):
        tag = m.group(0)
        def attr(n):
            mm = re.search(n + r'="([^"]*)"', tag)
            return mm.group(1) if mm else ""
        b = attr("bounds")
        mm = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not mm:
            continue
        x1,y1,x2,y2 = map(int, mm.groups())
        res.append({"text": attr("text"), "desc": attr("content-desc"), "pkg": attr("package"),
                    "x": (x1+x2)//2, "y": (y1+y2)//2, "y1": y1, "y2": y2})
    return res

def tap(n):
    sh("shell", "input", "tap", str(n["x"]), str(n["y"]))
    print("TAP", n["text"] or n["desc"], n["x"], n["y"])

def find(ns, *needles):
    for n in ns:
        blob = (n["text"] + " " + n["desc"])
        if any(k in blob for k in needles) and "ru.mobile.slicer" in n.get("pkg", "ru.mobile.slicer"):
            return n
    for n in ns:
        blob = (n["text"] + " " + n["desc"])
        if any(k in blob for k in needles):
            return n
    return None

def shot(name):
    data = sh("exec-out", "screencap", "-p", bin=True, check=False)
    open(os.path.join(out, name), "wb").write(data)
    print("SHOT", name, len(data))

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.5)
    sh("shell", "input", "swipe", "900", "1800", "900", "500", "250")
    time.sleep(0.5)

def sleep_screen():
    sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
    print("SCREEN_OFF")

wake()
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.5)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2.5)
xml = dump()
ns = nodes(xml)
print("FOCUS_TEXTS", [n["text"] for n in ns if n["text"]][:30])
shot("10_main.png")

# If lock/clock UI, swipe again
if any(t in texts(xml) for t in ["сб, 12 декабря", "вс,", "пн,"]) and "Модель" not in texts(xml):
    print("LOOKS_LOCKED")
    wake()
    time.sleep(1)
    xml = dump(); ns = nodes(xml)
    print("AFTER_UNLOCK", [n["text"] for n in ns if n["text"]][:30])

# Print tab
n = find(ns, "Печать")
if n:
    tap(n); time.sleep(2)
xml = dump(); ns = nodes(xml)
ts = [n["text"] for n in ns if n["text"]]
print("PRINT_TAB", ts[:45])
shot("11_print.png")

# Detect connection state
connected_hint = any(x in " ".join(ts) for x in ["Обновить", "Данные подключения", "Камера", "Файлы", "Готов", "Статус"])
need_wifi = any("Подключить по Wi" in x or "Подключить по Wi‑Fi" in x for x in ts)
print("NEED_WIFI", need_wifi, "HAS_CAMERA_BTN", any("Камера" == x for x in ts))

cam = find(ns, "Камера")
if cam:
    tap(cam); time.sleep(2)
    xml = dump(); ns = nodes(xml)
    print("CAMERA_DLG", [n["text"] for n in ns if n["text"]][:40])
    shot("12_camera.png")
    watch = find(ns, "Смотреть видео", "Смотреть")
    if watch:
        tap(watch); time.sleep(10)
        xml = dump(); ns = nodes(xml)
        print("AFTER_WATCH", [n["text"] for n in ns if n["text"]][:40])
        shot("13_watch.png")
    refr = find(ns, "Обновить сведения", "Обновить")
    if refr:
        tap(refr); time.sleep(8)
        xml = dump(); ns = nodes(xml)
        print("AFTER_REFRESH", [n["text"] for n in ns if n["text"]][:40])
        shot("14_refresh.png")
else:
    # maybe need connect first
    wifi = find(ns, "Подключить по Wi")
    if wifi:
        print("PRINTER_NOT_CONNECTED — открываю подключение")
        tap(wifi); time.sleep(2)
        xml = dump(); ns = nodes(xml)
        print("WIFI_DLG", [n["text"] for n in ns if n["text"]][:40])
        shot("15_wifi.png")

# Always turn screen off when done
sleep_screen()
