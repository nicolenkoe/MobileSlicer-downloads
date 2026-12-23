# -*- coding: utf-8 -*-
"""Fold6: open update UI and confirm it sees Drive working channel / offers or says current."""
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v117\ota")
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

sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
sh("shell", "wm", "dismiss-keyguard")
time.sleep(0.4)
sh("shell", "input", "swipe", "900", "1600", "900", "400", "200")
sh("shell", "svc", "power", "stayon", "true")
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
# open settings gear
tap(xml, "⚙") or tap(xml, "v0.117")
time.sleep(1.5)
xml = dump()
(out / "settings.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
print("SETTINGS", texts(xml)[:40])
# look for update
for needle in ("Обновлен", "Проверить обновлен", "Update", "обновление"):
    if tap(xml, needle):
        break
time.sleep(8)
xml = dump()
(out / "update.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
print("UPDATE", texts(xml)[:50])
joined = " ".join(texts(xml))
# installed is already 117 = Drive 117 → should say not required / already latest
ok = ("не требуется" in joined.lower()) or ("свеж" in joined.lower()) or ("0.117" in joined) or ("актуальн" in joined.lower())
print("OTA_OK", ok)
sh("shell", "svc", "power", "stayon", "false")
sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
