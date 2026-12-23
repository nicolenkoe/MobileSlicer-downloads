# -*- coding: utf-8 -*-
import os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v125")
apk124 = os.path.expandvars(r"%TEMP%\MobileSlicer-v0.124.apk")
apk125 = os.path.expandvars(r"%TEMP%\MobileSlicer-v0.125.apk")

def run(args, timeout=90):
    r = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return r.stdout.decode("utf-8", "replace")

def sh(*a, timeout=90):
    return run([adb, "-s", s, *a], timeout=timeout)

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]

def tap_text(xml, label):
    m = re.search(r'text="%s"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"' % re.escape(label), xml)
    if not m:
        return False
    x = (int(m.group(1)) + int(m.group(3))) // 2
    y = (int(m.group(2)) + int(m.group(4))) // 2
    print("TAP", label, x, y)
    sh("shell", "input", "tap", str(x), str(y))
    return True

print("UNINSTALL", sh("uninstall", "ru.mobile.slicer").strip())
print("INSTALL124", run([adb, "-s", s, "install", apk124]).strip())
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(5)
xml = dump()
print("START", texts(xml)[:25])
if "Choose appearance" in texts(xml) or any("Bambu" in t for t in texts(xml)):
    tap_text(xml, "Bambu ✓") or tap_text(xml, "Bambu")
    time.sleep(4)
    xml = dump()
    print("AFTER_THEME", texts(xml)[:25])
for label in ("ПОНЯТНО", "Got it"):
    if label in texts(xml) and not any("Update available" in t for t in texts(xml)):
        tap_text(xml, label)
        time.sleep(2)
        xml = dump()
        print("AFTER", label, texts(xml)[:20])
if not any("Update available" in t or "Доступно обновление" in t for t in texts(xml)):
    tap_text(xml, "v0.124")
    time.sleep(5)
    xml = dump()
    print("AFTER_VERSION", texts(xml)[:25])
t = texts(xml)
(out / "post_pub_124_offer.txt").write_text("\n".join(t), encoding="utf-8")
print("OFFER", t[:25])
print("RESTORE125", run([adb, "-s", s, "install", "-r", apk125]).strip())
