# -*- coding: utf-8 -*-
import re, subprocess, time, os, socket
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera")
out.mkdir(parents=True, exist_ok=True)
ip = "192.168.3.224"

def sh(*a, bin=False):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

def tap(xml, needle):
    for m in re.finditer(r'text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            x = (int(m.group(2)) + int(m.group(4))) // 2
            y = (int(m.group(3)) + int(m.group(5))) // 2
            sh("shell", "input", "tap", str(x), str(y))
            print("TAP", m.group(1)[:60], x, y)
            return True
    print("MISS", needle)
    return False

def shot(n):
    (out / n).write_bytes(sh("exec-out", "screencap", "-p", bin=True))
    print("SHOT", n)

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.4)
    sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")
    time.sleep(0.5)
    # keep awake during test
    sh("shell", "svc", "power", "stayon", "true")

# probe camera port from PC
print("PROBE_322")
try:
    sock = socket.create_connection((ip, 322), timeout=3)
    sock.close()
    print("PORT_322_OPEN")
except Exception as e:
    print("PORT_322", type(e).__name__, e)

wake()
sh("logcat", "-c")
# bring app front
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
print("NOW", texts(xml)[:25])
shot("60_now.png")

# nav Печать if needed
if "Камера" not in texts(xml) and "Bambu Lab H2C" not in " ".join(texts(xml)):
    hits = []
    for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if hits:
        hits.sort(key=lambda p: p[1])
        sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
        time.sleep(2)
        xml = dump()
        print("PRINT", texts(xml)[:30])

# if status missing, tap Обновить on print page
joined = " ".join(texts(xml))
if "Статус:" not in joined and "Обновить" in texts(xml):
    tap(xml, "Обновить")
    time.sleep(8)
    xml = dump()
    print("STATUS", texts(xml)[:35])

if not tap(xml, "Камера"):
    # maybe already in camera dialog
    pass
time.sleep(2)
xml = dump()
print("CAM", texts(xml)[:40])
shot("61_cam.png")

# Prefer refresh first, then watch
if tap(xml, "Обновить сведения") or tap(xml, "Исправить"):
    for i in range(25):
        time.sleep(1)
        wake()
        xml = dump()
        ts = texts(xml)
        if any("Смотреть" in t for t in ts) and "Получение" not in " ".join(ts):
            print("REFRESHED", i, ts[:35])
            break
        if i % 5 == 0:
            print("REF_WAIT", i, ts[:15])
    shot("62_refreshed.png")

xml = dump()
if tap(xml, "Смотреть"):
    for i in range(25):
        time.sleep(1)
        wake()
        xml = dump()
        ts = texts(xml)
        joined = " ".join(ts)
        if any(k in joined for k in ("Ошибка", "PLAY", "ERROR", "Исправить", "не удал", "Сертификат", "Поток")):
            print("WATCH_RESULT", i, ts[:40])
            break
        # video surface may have no text change — check for disappearance of Смотреть label alone isn't enough
        if i in (5, 10, 15, 20):
            print("WATCH_WAIT", i, ts[:25])
            shot(f"63_watch_{i}.png")
    shot("64_watch_final.png")
    xml = dump()
    print("FINAL", texts(xml)[:45])

# also try certificate check
if tap(xml, "Проверить сертификат"):
    time.sleep(8)
    wake()
    xml = dump()
    print("CERT", texts(xml)[:40])
    shot("65_cert.png")

logs = sh("logcat", "-d", "-t", "400")
interesting = []
for line in logs.splitlines():
    low = line.lower()
    if any(k in low for k in ("camera", "rtsp", "tunnel", "exoplayer", "mediaplayer", "play ", "liveview", "slicer", "ssl", "certificate")):
        interesting.append(line)
(out / "66_logcat.txt").write_text("\n".join(interesting[-120:]), encoding="utf-8")
print("LOG_LINES", len(interesting))
for line in interesting[-40:]:
    print(line)

sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
print("SCREEN_OFF")
