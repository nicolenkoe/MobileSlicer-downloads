# -*- coding: utf-8 -*-
"""Fold6: switch to A1 without Wi‑Fi → Camera/Files Problem→Action gates."""
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v117\gates")
out.mkdir(parents=True, exist_ok=True)

def sh(*a):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.stdout.decode("utf-8", "replace")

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
            print("TAP", m.group(1)[:70])
            return True
    print("MISS", needle)
    return False

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.3)
    sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")

wake()
sh("shell", "svc", "power", "stayon", "true")
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
hits = []
for m in re.finditer(r'text="Печать"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
    hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
hits.sort(key=lambda p: p[1])
sh("shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
time.sleep(1.5)
xml = dump()
# open printer list
tap(xml, "Bambu Lab H2C") or tap(xml, "▾")
time.sleep(1)
xml = dump()
print("PICKER", [t for t in texts(xml) if "Bambu" in t or "Anycubic" in t or "A1" in t])
tap(xml, "A1 №1") or tap(xml, "Bambu Lab A1 №1") or tap(xml, "A1")
time.sleep(1.5)
xml = dump()
(out / "a1_print.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
print("A1", texts(xml)[:30])

ok_cam = False
ok_files = False
if tap(xml, "Камера"):
    time.sleep(1.2)
    xml = dump()
    (out / "a1_camera_gate.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
    joined = " ".join(texts(xml))
    ok_cam = ("Подключить" in joined) or ("Wi" in joined)
    print("CAM", ok_cam, texts(xml)[:25])
    tap(xml, "Закрыть") or sh("shell", "input", "keyevent", "4")
    time.sleep(0.8)
    xml = dump()

if tap(xml, "Файлы"):
    time.sleep(1.2)
    xml = dump()
    (out / "a1_files_gate.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
    joined = " ".join(texts(xml))
    ok_files = ("Подключить" in joined) or ("Wi" in joined) or ("сначала" in joined.lower())
    print("FILES", ok_files, texts(xml)[:25])
    tap(xml, "Закрыть") or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# back to H2C
xml = dump()
tap(xml, "A1") or tap(xml, "Bambu Lab A1") or tap(xml, "▾")
time.sleep(1)
xml = dump()
tap(xml, "Bambu Lab H2C")
time.sleep(2)
xml = dump()
(out / "back_h2c.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
print("BACK", texts(xml)[:20])
print("RESULT cam", ok_cam, "files", ok_files)
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
