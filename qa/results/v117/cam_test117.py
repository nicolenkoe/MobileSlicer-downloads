# -*- coding: utf-8 -*-
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v117\camera")
out.mkdir(parents=True, exist_ok=True)
apk = r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.117.apk"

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
            print("TAP", m.group(1)[:70], x, y)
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
    time.sleep(0.4)
    sh("shell", "svc", "power", "stayon", "true")

wake()
print("INSTALL")
print(sh("install", "-r", apk)[-200:])
time.sleep(1)
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.5)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(3)
xml = dump()
print("START", texts(xml)[:25])
shot("01_start.png")

# dismiss WhatsNew / dialogs
for _ in range(4):
    ts = texts(xml)
    if any("Понятно" in t or "ПОНЯТНО" in t for t in ts):
        tap(xml, "Понятно") or tap(xml, "ПОНЯТНО")
        time.sleep(1)
        xml = dump()
        continue
    if any("Закрыть" in t for t in ts) and any("Что нового" in t for t in ts):
        tap(xml, "Понятно")
        time.sleep(1)
        xml = dump()
        continue
    break

# nav print
hits = []
for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
if hits:
    hits.sort(key=lambda p: p[1])
    sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    time.sleep(2)
    xml = dump()
print("PRINT", texts(xml)[:35])
shot("02_print.png")

joined = " ".join(texts(xml))
if "Статус:" not in joined and "Подключить по Wi" in joined:
    # reconnect with studio code
    code = re.search(
        r'"31B8BP612400429"\s*:\s*"([^"]+)"',
        Path(os.path.expandvars(r"%APPDATA%\BambuStudio\BambuStudio.conf")).read_text(encoding="utf-8", errors="replace"),
    ).group(1)
    tap(xml, "Подключить по Wi")
    time.sleep(1.2)
    xml = dump()
    tap(xml, "Найти по Wi")
    time.sleep(9)
    xml = dump()
    tap(xml, "H2C")
    time.sleep(1.2)
    xml = dump()
    tap(xml, "Введите код") or tap(xml, "Код с экрана")
    time.sleep(0.3)
    for _ in range(30):
        sh("shell", "input", "keyevent", "67")
    sh("shell", "input", "text", code)
    sh("shell", "input", "keyevent", "KEYCODE_BACK")
    time.sleep(0.8)
    xml = dump()
    tap(xml, "ПОДКЛЮЧИТЬСЯ")
    for i in range(25):
        time.sleep(1)
        xml = dump()
        if "ПОДКЛЮЧИТЬСЯ" not in texts(xml):
            print("CONNECTED", i, texts(xml)[:30])
            break
    shot("03_connected.png")
elif "Обновить" in texts(xml):
    tap(xml, "Обновить")
    time.sleep(6)
    xml = dump()
    print("STATUS", texts(xml)[:35])

if not tap(xml, "Камера"):
    xml = dump()
    tap(xml, "Камера")
time.sleep(2)
xml = dump()
print("CAM", texts(xml)[:40])
shot("04_cam.png")

# dismiss whatsnew if it stole focus
if any("Что нового" in t for t in texts(xml)):
    tap(xml, "Понятно")
    time.sleep(1)
    xml = dump()
    tap(xml, "Камера")
    time.sleep(2)
    xml = dump()

tap(xml, "Смотреть")
alive = False
for i in range(28):
    time.sleep(1)
    wake()
    xml = dump()
    ts = texts(xml)
    joined = " ".join(ts)
    print("W", i, [t for t in ts if any(k in t for k in ("Видео", "Ошиб", "PLAY", "ERROR", "Исправить", "Поток", "Служба", "формат", "Буфер", "Подключ"))])
    if "Видео в реальном времени" in joined or "●" in joined:
        alive = True
        print("LIVE_OK", i)
        shot("05_live.png")
        break
    if any(k in joined for k in ("Исправить", "Ошибка", "PLAY", "ERROR", "Поток не", "формат", "Служба")):
        print("FAIL", ts[:45])
        shot("05_fail.png")
        break
    if i in (5, 12, 20):
        shot(f"05_wait_{i}.png")
else:
    shot("05_timeout.png")
    print("TIMEOUT", texts(xml)[:45])

(out / "result.txt").write_text(
    f"alive={alive}\ntexts={texts(xml)[:50]}\n", encoding="utf-8"
)
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
print("DONE", "LIVE" if alive else "NO_LIVE")
