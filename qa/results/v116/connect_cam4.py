# -*- coding: utf-8 -*-
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera")
out.mkdir(parents=True, exist_ok=True)
code = re.search(
    r'"31B8BP612400429"\s*:\s*"([^"]+)"',
    Path(os.path.expandvars(r"%APPDATA%\BambuStudio\BambuStudio.conf")).read_text(encoding="utf-8", errors="replace"),
).group(1)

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
            print("TAP", m.group(1), x, y)
            return True
    print("MISS", needle)
    return False

def shot(n):
    (out / n).write_bytes(sh("exec-out", "screencap", "-p", bin=True))
    print("SHOT", n)

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.5)
    sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")
    time.sleep(0.5)

wake()
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.8)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(3)
xml = dump()
print("START", texts(xml)[:20])
shot("50_start.png")

# bottom Печать
hits = []
for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    hits.append(((int(m.group(1)) + int(m.group(3))) // 2, (int(m.group(2)) + int(m.group(4))) // 2))
if not hits:
    # swipe unlock again
    wake(); time.sleep(1); xml = dump(); print("RETRY", texts(xml)[:20])
    for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1)) + int(m.group(3))) // 2, (int(m.group(2)) + int(m.group(4))) // 2))
if not hits:
    raise SystemExit("NO_PRINT_TAB")
hits.sort(key=lambda p: p[1])
sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
print("NAV_PRINT", hits[-1])
time.sleep(2)
xml = dump()
print("PRINT", texts(xml)[:25])

tap(xml, "Подключить по Wi")
time.sleep(1.5)
xml = dump()
tap(xml, "Найти по Wi")
time.sleep(9)
xml = dump()
print("DISC", [t for t in texts(xml) if "Bambu" in t][:5])
tap(xml, "H2C")
time.sleep(1.5)
xml = dump()
print("FORM", texts(xml)[:25])

# code field
if not tap(xml, "Введите код"):
    tap(xml, "Код с экрана")
time.sleep(0.3)
for _ in range(30):
    sh("shell", "input", "keyevent", "67")
sh("shell", "input", "text", code)
print("TYPED")
# hide IME
sh("shell", "input", "keyevent", "KEYCODE_BACK")
time.sleep(1)
xml = dump()
print("PRE_CONNECT", texts(xml)[:25])
tap(xml, "ПОДКЛЮЧИТЬСЯ")

ok = False
for i in range(30):
    time.sleep(1)
    xml = dump()
    ts = texts(xml)
    joined = " ".join(ts)
    if "ПОДКЛЮЧИТЬСЯ" not in ts and "Подключение ·" not in joined:
        print("CONNECTED_OR_OTHER", i, ts[:30])
        ok = True
        break
    if any(k in joined for k in ("Ошибка", "не удал", "не совпал", "остановлен")):
        print("FAIL_DIALOG", ts[:35])
        shot("51_fail.png")
        break
    if i % 5 == 0:
        print("WAIT", i)
shot("52_after.png")
xml = dump()
print("FINAL", texts(xml)[:40])

if tap(xml, "Камера"):
    time.sleep(2)
    xml = dump()
    print("CAM", texts(xml)[:40])
    shot("53_cam.png")
    if tap(xml, "Смотреть"):
        time.sleep(18)
        xml = dump()
        print("WATCH", texts(xml)[:40])
        shot("54_watch.png")
    if tap(xml, "Обновить"):
        time.sleep(14)
        xml = dump()
        print("REF", texts(xml)[:40])
        shot("55_ref.png")
        if tap(xml, "Смотреть"):
            time.sleep(18)
            xml = dump()
            print("WATCH2", texts(xml)[:40])
            shot("56_watch2.png")

sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
print("SCREEN_OFF")
