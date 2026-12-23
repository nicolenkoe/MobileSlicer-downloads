# -*- coding: utf-8 -*-
import re, subprocess, time, os

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera"
os.makedirs(out, exist_ok=True)

def sh(*a, bin=False):
    raw = subprocess.check_output([adb, "-s", s, *a], stderr=subprocess.STDOUT)
    return raw if bin else raw.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]{1,})"', xml)]

def tap_text(xml, needle):
    for m in re.finditer(r'text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            x = (int(m.group(2)) + int(m.group(4))) // 2
            y = (int(m.group(3)) + int(m.group(5))) // 2
            sh("shell", "input", "tap", str(x), str(y))
            print("TAP", m.group(1), x, y)
            return True
    for m in re.finditer(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"[^>]*text="([^"]*)"', xml):
        if needle in m.group(5):
            x = (int(m.group(1)) + int(m.group(3))) // 2
            y = (int(m.group(2)) + int(m.group(4))) // 2
            sh("shell", "input", "tap", str(x), str(y))
            print("TAP", m.group(5), x, y)
            return True
    print("MISS", needle)
    return False

def shot(name):
    data = sh("exec-out", "screencap", "-p", bin=True)
    path = os.path.join(out, name)
    open(path, "wb").write(data)
    print("SHOT", name, len(data))

# prefs: which printers have IP (no secrets printed)
try:
    pref = sh("shell", "run-as", "ru.mobile.slicer", "cat", "shared_prefs/ru.mobile.slicer_preferences.xml")
except Exception as e:
    pref = str(e)
ips = re.findall(r'name="ip:([^"]+)"[^>]*>([^<]*)<', pref)
print("IP_KEYS", [(a, b) for a, b in ips])
print("HAS_H2C_IP", any("H2C" in a and b for a, b in ips))

sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
sh("shell", "wm", "dismiss-keyguard")
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
print("MAIN", texts(xml)[:25])
shot("01_main.png")

# go Print tab
if not tap_text(xml, "Печать"):
    # try bottom nav last item
    sh("shell", "input", "tap", "1600", "2000")
time.sleep(1.5)
xml = dump()
print("PRINT", texts(xml)[:40])
shot("02_print.png")

# open Camera
if tap_text(xml, "Камера"):
    time.sleep(1.5)
    xml = dump()
    print("CAM", texts(xml)[:50])
    shot("03_camera.png")
    # try Смотреть
    if tap_text(xml, "Смотреть") or tap_text(xml, "Смотреть видео"):
        time.sleep(8)
        xml = dump()
        print("WATCH", texts(xml)[:50])
        shot("04_watch.png")
    if tap_text(xml, "Обновить") or tap_text(xml, "Обновить сведения"):
        time.sleep(6)
        xml = dump()
        print("REFRESH", texts(xml)[:50])
        shot("05_refresh.png")
else:
    print("NO_CAMERA_BUTTON")

# logcat camera errors
log = sh("shell", "logcat", "-d", "-t", "80")
for line in log.splitlines():
    if any(k in line.lower() for k in ("camera", "rtsp", "liveview", "mobile.slicer", "exoplayer", "mediaplayer")):
        if "error" in line.lower() or "fail" in line.lower() or "Exception" in line or "Камер" in line:
            print("LOG", line[:200])
