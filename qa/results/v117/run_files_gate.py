# -*- coding: utf-8 -*-
"""Fold6: Files/Camera gates without connected printer; then restore H2C from Studio code."""
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v117\gates")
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
            print("TAP", m.group(1)[:60], x, y)
            return True
    print("MISS", needle)
    return False

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.3)
    sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")
    time.sleep(0.4)

def nav_print(xml):
    hits = []
    for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits:
        return False
    hits.sort(key=lambda p: p[1])
    sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    return True

def save(name, xml):
    (out / f"{name}.txt").write_text("\n".join(texts(xml)), encoding="utf-8")

wake()
sh("shell", "svc", "power", "stayon", "true")
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
if any("ПОНЯТНО" in t for t in texts(xml)):
    tap(xml, "ПОНЯТНО"); time.sleep(1); xml = dump()
nav_print(xml); time.sleep(1.5); xml = dump()

# switch to Anycubic (no Wi‑Fi) to get empty gates
if tap(xml, "Bambu Lab H2C") or tap(xml, "Список принтеров") or tap(xml, "▾"):
    time.sleep(1); xml = dump()
    if not tap(xml, "Anycubic"):
        # open picker via title
        for n in ("Anycubic Kobra", "A1 №1", "Bambu Lab A1"):
            if tap(xml, n):
                break
    time.sleep(1.5); xml = dump()
save("printer_switched", xml)
print("AFTER_SWITCH", texts(xml)[:25])

# Camera gate
if tap(xml, "Камера"):
    time.sleep(1.2); xml = dump(); save("camera_gate", xml)
    joined = " ".join(texts(xml))
    print("CAM_GATE", "Подключить" in joined, texts(xml)[:20])
    tap(xml, "Закрыть") or sh("shell", "input", "keyevent", "4")
    time.sleep(0.8); xml = dump()

# Files gate
if tap(xml, "Файлы"):
    time.sleep(1.2); xml = dump(); save("files_gate", xml)
    joined = " ".join(texts(xml))
    print("FILES_GATE", texts(xml)[:25])
    tap(xml, "Закрыть") or tap(xml, "Назад") or sh("shell", "input", "keyevent", "4")
    time.sleep(0.8); xml = dump()

# Restore H2C
if tap(xml, "Anycubic") or tap(xml, "▾") or tap(xml, "Список"):
    time.sleep(1); xml = dump()
tap(xml, "Bambu Lab H2C")
time.sleep(1.5); xml = dump()
# reconnect if needed
joined = " ".join(texts(xml))
if "Подключить по Wi" in joined or "Состояние не получено" in joined:
    tap(xml, "Подключить по Wi")
    time.sleep(1); xml = dump()
    tap(xml, "Найти по Wi")
    time.sleep(9); xml = dump()
    tap(xml, "H2C")
    time.sleep(1); xml = dump()
    tap(xml, "Введите код") or tap(xml, "Код с экрана")
    time.sleep(0.2)
    for _ in range(30):
        sh("shell", "input", "keyevent", "67")
    sh("shell", "input", "text", code)
    sh("shell", "input", "keyevent", "KEYCODE_BACK")
    time.sleep(0.6); xml = dump()
    tap(xml, "ПОДКЛЮЧИТЬСЯ")
    for i in range(20):
        time.sleep(1); xml = dump()
        if "ПОДКЛЮЧИТЬСЯ" not in texts(xml):
            print("RECONNECTED", i); break
save("restored", xml)
print("FINAL", texts(xml)[:30])
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
print("DONE")
