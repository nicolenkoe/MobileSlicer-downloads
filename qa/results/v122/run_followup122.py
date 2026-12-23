# -*- coding: utf-8 -*-
"""Follow-up independent QA for v0.122: update check, AMS, printers, landscape camera."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v122\emu")
log_path = out / "followup_log.txt"
results = {}

def L(msg):
    print(msg, flush=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

def sh(*a, bin=False, timeout=50):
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
    png = sh("exec-out", "screencap", "-p", bin=True)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:12]}")
    return xml

def tap_match(xml, needle, prefer_bottom=False):
    hits = []
    for n in nodes(xml):
        if n["pkg"] != "ru.mobile.slicer":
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

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.4)

if log_path.exists():
    log_path.unlink()

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "user_rotation", "0")
time.sleep(0.6)

launch()
xml = dump()
save("fu_start", xml)

# Update check on installed 0.122 vs Drive 0.122
tap_any(xml, ("v0.122", "Version 0.122", "Check for updates"))
time.sleep(5.0)
xml = dump()
save("fu_update", xml)
blob = " | ".join(labels(xml))
results["update_labels"] = labels(xml)
results["update_no_download"] = any(x in blob for x in (
    "Up to date", "Update not required", "Обновление не требуется",
    "No download was started", "Ничего не скачано", "самая свежая", "latest",
    "Nothing downloaded",
))
results["update_offers_download"] = ("UPDATE NOW" in blob) or ("Download" in blob) or ("Обновить сейчас" in blob)
tap_any(xml, ("OK", "ОК", "LATER", "Later", "Close", "Закрыть"))
time.sleep(0.6)

xml = dump()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(0.8)
xml = dump()
if tap_any(xml, ("Список принтеров", "Printer list", "Bambu Lab H2C")):
    time.sleep(1.0)
    xml = dump()
    save("fu_printers", xml)
    results["printers_labels"] = labels(xml)
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.6)

xml = dump()
tap_any(xml, ("Prepare", "Подготовка"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_prepare", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.1)
    xml = dump()
    save("fu_ams", xml)
    results["ams_labels"] = labels(xml)
    results["ams_problem_action"] = any("Connect" in t or "Wi" in t or "Подключ" in t for t in labels(xml))
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.6)

# Landscape with stronger scroll
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.2)
launch()
xml = dump()
save("fu_land_start", xml)
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_land_print", xml)
results["land_camera_first"] = any(t in labels(xml) for t in ("Camera", "Камера"))
# landscape 2400x1080: swipe up in content area
for i, (x1, y1, x2, y2) in enumerate(((1200, 820, 1200, 220), (1200, 780, 1200, 180), (1200, 700, 1200, 160))):
    if any(t in labels(xml) for t in ("Camera", "Камера")):
        break
    sh("shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), "350")
    time.sleep(0.8)
    xml = dump()
    save(f"fu_land_scroll{i+1}", xml)
results["land_camera_after_scroll"] = any(t in labels(xml) for t in ("Camera", "Камера"))
results["land_scroll_labels"] = labels(xml)
if results["land_camera_after_scroll"] or results["land_camera_first"]:
    tap_any(xml, ("Камера", "Camera"))
    time.sleep(1.2)
    xml = dump()
    save("fu_land_camera", xml)
    results["land_camera_labels"] = labels(xml)
    tap_any(xml, ("Close", "Закрыть"))

sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
launch()
xml = dump()
save("fu_restored", xml)

# prefs / whatsnew
prefs = sh("shell", "run-as", "ru.mobile.slicer", "cat", "shared_prefs/ru.mobile.slicer_preferences.xml")
(out / "fu_prefs.txt").write_text(prefs, encoding="utf-8")
results["run_as_ok"] = "seenWhatsNew" in prefs or "<?xml" in prefs

(out / "followup.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("FOLLOWUP_DONE")
print("OK")
