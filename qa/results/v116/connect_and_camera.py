# -*- coding: utf-8 -*-
"""Connect H2C using BambuStudio-stored access code; open camera; sleep screen after.
Secrets loaded from BambuStudio.conf — never printed."""
import json, re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "RFCX7071S8J"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v116\camera")
out.mkdir(parents=True, exist_ok=True)

conf_path = Path(os.path.expandvars(r"%APPDATA%\BambuStudio\BambuStudio.conf"))
raw = conf_path.read_text(encoding="utf-8", errors="replace")
h2c_sn = "31B8BP612400429"
h2c_ip = "192.168.3.224"
# Extract without full JSON parse (file can be messy)
m = re.search(r'"' + re.escape(h2c_sn) + r'"\s*:\s*"([^"]+)"', raw)
h2c_code = m.group(1) if m else None
if not h2c_code:
    raise SystemExit("NO_H2C_CODE")
print("HAVE_CODE", True, "len", len(h2c_code))

def sh(*a, bin=False):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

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
        res.append({
            "text": attr("text"), "desc": attr("content-desc"), "cls": attr("class"),
            "x": (x1+x2)//2, "y": (y1+y2)//2, "y1": y1
        })
    return res

def tap_needle(xml, *needles):
    ns = nodes(xml)
    for n in ns:
        blob = n["text"] + " " + n["desc"]
        if any(k in blob for k in needles):
            sh("shell", "input", "tap", str(n["x"]), str(n["y"]))
            print("TAP", n["text"] or n["desc"])
            return True
    print("MISS", needles)
    return False

def shot(name):
    data = sh("exec-out", "screencap", "-p", bin=True)
    (out / name).write_bytes(data)
    print("SHOT", name, len(data))

def wake():
    sh("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    sh("shell", "wm", "dismiss-keyguard")
    time.sleep(0.4)

def sleep_screen():
    sh("shell", "input", "keyevent", "KEYCODE_SLEEP")
    print("SCREEN_OFF")

def clear_field():
    # select-all delete
    sh("shell", "input", "keyevent", "KEYCODE_MOVE_END")
    for _ in range(40):
        sh("shell", "input", "keyevent", "KEYCODE_DEL")

def type_text(t):
    # adb input text — escape spaces
    esc = t.replace(" ", "%s").replace("'", "\\'")
    sh("shell", "input", "text", esc)

wake()
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2)
xml = dump()
tap_needle(xml, "Печать")
time.sleep(1.5)
xml = dump()
tap_needle(xml, "Подключить по Wi")
time.sleep(1.5)
xml = dump()
print("DLG", texts(xml)[:25])

# Prefer discover pick H2C then fill code
if tap_needle(xml, "Найти по Wi"):
    time.sleep(8)
    xml = dump()
    print("DISC", [t for t in texts(xml) if "Bambu" in t or "Найдено" in t or "ОТМЕНА" in t][:10])
    if tap_needle(xml, "H2C", "31B8BP", "192.168.3.224"):
        time.sleep(1.5)
        xml = dump()

# Focus code field — look for EditText near "Код" or hint
ns = nodes(xml)
edits = [n for n in ns if "EditText" in n["cls"]]
print("EDIT_COUNT", len(edits), [(e["desc"], e["text"], e["y1"]) for e in edits])
# Usually last edit is code; serial may already be filled
code_edit = None
for e in edits:
    if "код" in (e["desc"] + e["text"]).lower() or "access" in (e["desc"] + e["text"]).lower() or "Введите" in e["text"]:
        code_edit = e
if code_edit is None and edits:
    code_edit = edits[-1]
if code_edit:
    sh("shell", "input", "tap", str(code_edit["x"]), str(code_edit["y"]))
    time.sleep(0.3)
    clear_field()
    type_text(h2c_code)
    print("CODE_TYPED")
else:
    print("NO_CODE_FIELD")

time.sleep(0.5)
xml = dump()
if not tap_needle(xml, "ПОДКЛЮЧИТЬСЯ", "Подключиться"):
    tap_needle(xml, "ПОДКЛЮЧИТЬ")
time.sleep(12)
xml = dump()
print("AFTER_CONNECT", texts(xml)[:40])
shot("20_after_connect.png")

# Open camera
xml = dump()
if tap_needle(xml, "Камера"):
    time.sleep(2)
    xml = dump()
    print("CAM", texts(xml)[:40])
    shot("21_camera.png")
    if tap_needle(xml, "Смотреть видео", "Смотреть"):
        time.sleep(12)
        xml = dump()
        print("WATCH", texts(xml)[:40])
        shot("22_watch.png")
    if tap_needle(xml, "Обновить сведения", "Обновить"):
        time.sleep(10)
        xml = dump()
        print("REFRESH", texts(xml)[:40])
        shot("23_refresh.png")
        if tap_needle(xml, "Смотреть видео", "Смотреть"):
            time.sleep(12)
            xml = dump()
            print("WATCH2", texts(xml)[:40])
            shot("24_watch2.png")

# logcat hints without secrets
log = sh("shell", "logcat", "-d", "-t", "60")
for line in log.splitlines():
    low = line.lower()
    if any(k in low for k in ("camera", "rtsp", "liveview", "tunnel", "exoplayer")) and (
        "error" in low or "fail" in low or "exception" in low or "успе" in line.lower() or "подключ" in line.lower()
    ):
        # redact possible codes
        print("LOG", re.sub(r"[0-9a-fA-F]{8}", "********", line)[:180])

sleep_screen()
