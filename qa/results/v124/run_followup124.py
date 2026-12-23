# -*- coding: utf-8 -*-
"""Follow-up independent QA v0.124: landscape camera, update, AMS, printers."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v124\emu")
log_path = out / "followup_log.txt"
results = {}

def L(msg):
    print(msg, flush=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

def sh(*a, bin=False, timeout=90):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def labels(xml):
    texts = [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]
    descs = [m.group(1) for m in re.finditer(r'content-desc="([^"]*)"', xml) if m.group(1)]
    return texts + descs

def pkg_ok(xml):
    return 'package="ru.mobile.slicer"' in xml

def nodes(xml):
    items = []
    for m in re.finditer(r"<node [^>]*>", xml):
        tag = m.group(0)
        def attr(name, tag=tag):
            mm = re.search(rf'{name}="([^"]*)"', tag)
            return mm.group(1) if mm else ""
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
        if not b:
            continue
        items.append({
            "text": attr("text"), "desc": attr("content-desc"), "pkg": attr("package"),
            "x1": int(b.group(1)), "y1": int(b.group(2)),
            "x2": int(b.group(3)), "y2": int(b.group(4)),
        })
    return items

def save(name, xml=None):
    if xml is None:
        xml = dump()
    (out / f"{name}.xml").write_text(xml, encoding="utf-8")
    (out / f"{name}.txt").write_text("\n".join(labels(xml)), encoding="utf-8")
    try:
        png = sh("exec-out", "screencap", "-p", bin=True, timeout=90)
        if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
            (out / f"{name}.png").write_bytes(png)
        else:
            L("PNG_FAIL " + name)
    except Exception as e:
        L("PNG_EXC " + name + " " + str(e))
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:12]}")
    return xml

def tap_match(xml, needle, prefer_bottom=False, any_pkg=False):
    hits = []
    for n in nodes(xml):
        if not any_pkg and n["pkg"] != "ru.mobile.slicer":
            continue
        blob = n["text"] or n["desc"]
        if blob and needle.lower() in blob.lower():
            hits.append(n)
    if not hits:
        L("MISS " + needle)
        return False
    n = sorted(hits, key=lambda z: z["y1"])[-1] if prefer_bottom else hits[0]
    x = (n["x1"] + n["x2"]) // 2
    y = (n["y1"] + n["y2"]) // 2
    sh("shell", "input", "tap", str(x), str(y))
    L(f"TAP {needle} -> {(n['text'] or n['desc'])[:80]} @{x},{y}")
    return True

def tap_any(xml, needles, **kw):
    for needle in needles:
        if tap_match(xml, needle, **kw):
            return needle
    return None

def dialog_root_bounds(xml):
    m = re.search(r'package="ru.mobile.slicer"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        return None
    return [int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))]

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.4)

def ensure_app():
    xml = dump()
    if pkg_ok(xml) and any(t in labels(xml) for t in ("Print", "Печать", "Model", "Модель")):
        return xml
    launch()
    return dump()

if log_path.exists():
    log_path.unlink()

# restore portrait defaults first
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "0")
time.sleep(0.8)
launch()
xml = ensure_app()
save("fu_start", xml)
results["fu_start_pkg"] = pkg_ok(xml)
results["fu_start_labels"] = labels(xml)[:20]

# update check
xml = dump()
upd = tap_any(xml, ("v0.124", "Version 0.124", "Check for updates"))
time.sleep(5.5)
xml = dump()
save("fu_update", xml)
results["update_labels"] = labels(xml)
ublob = " | ".join(labels(xml))
results["update_pkg"] = pkg_ok(xml)
results["update_no_download"] = any(x in ublob for x in (
    "Nothing downloaded", "No download was started", "Ничего не скачано",
    "Update not required", "Up to date", "Обновление не требуется", "самая свежая",
))
results["update_offers_old"] = (("0.123" in ublob or "0.122" in ublob) and
    any(x in ublob for x in ("Download", "UPDATE NOW", "Обновить", "Скачать")))
tap_any(xml, ("OK", "ОК", "Close", "Закрыть", "Later", "Позже", "LATER"))
time.sleep(0.6)

# printers
xml = dump()
if not pkg_ok(xml):
    launch(); xml = dump()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_print", xml)
if tap_any(xml, ("Список принтеров", "Printer list", "Bambu Lab H2C")):
    time.sleep(1.1)
    xml = dump()
    save("fu_printers", xml)
    results["printers_labels"] = labels(xml)
    results["printers_pkg"] = pkg_ok(xml)
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)

# AMS
xml = dump()
if not pkg_ok(xml):
    launch(); xml = dump()
tap_any(xml, ("Prepare", "Подготовка"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_prepare", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.1)
    xml = dump()
    save("fu_ams", xml)
    results["ams_labels"] = labels(xml)
    results["ams_pkg"] = pkg_ok(xml)
    results["ams_wifi"] = any("Connect" in t or "Wi" in t or "Подключ" in t for t in labels(xml))
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "ОТМЕНА")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.6)

# landscape
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.4)
launch()
xml = dump()
save("land_start", xml)
results["land_wm"] = sh("shell", "wm", "size").strip()
results["land_rotation"] = sh("shell", "settings", "get", "system", "user_rotation").strip()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("land_print", xml)
results["land_print"] = labels(xml)
results["land_camera_first"] = any(t in labels(xml) for t in ("Camera", "Камера"))
# landscape swipe using current dump bounds of screen
root = dialog_root_bounds(xml)
sw = 2400
shgt = 1080
m = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
if m:
    sw, shgt = int(m.group(1)), int(m.group(2))
cx = sw // 2
for i in range(3):
    if any(t in labels(xml) for t in ("Camera", "Камера")):
        break
    sh("shell", "input", "swipe", str(cx), str(int(shgt * 0.78)), str(cx), str(int(shgt * 0.22)), "350")
    time.sleep(0.8)
    xml = dump()
    save(f"land_scroll{i+1}", xml)
results["land_camera_after_scroll"] = any(t in labels(xml) for t in ("Camera", "Камера"))
if results["land_camera_after_scroll"] or results["land_camera_first"]:
    tap_any(xml, ("Камера", "Camera"))
    time.sleep(1.3)
    xml = dump()
    save("land_camera", xml)
    results["land_camera"] = labels(xml)
    results["land_wifi"] = any("Connect over Wi" in t or "Подключить по Wi" in t for t in labels(xml))
    b = dialog_root_bounds(xml)
    results["land_dialog_bounds"] = b
    if b:
        results["land_dialog_w"] = b[2] - b[0]
        results["land_screen_w"] = sw
        results["land_ratio"] = round((b[2] - b[0]) / sw, 3) if sw else None
    tap_any(xml, ("Close", "Закрыть"))
    time.sleep(0.5)

# restore
sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
time.sleep(0.8)
launch()
xml = dump()
save("99_restored", xml)
results["restored_pkg"] = pkg_ok(xml)
crash = sh("logcat", "-d", "-t", "200", "AndroidRuntime:E", "*:S")
(out / "crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
(out / "followup.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("FOLLOWUP124_DONE")
print("OK")
