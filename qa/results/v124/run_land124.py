# -*- coding: utf-8 -*-
"""Landscape camera gate retry for v0.124."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v124\emu")
log_path = out / "land_retry_log.txt"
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
    png = sh("exec-out", "screencap", "-p", bin=True, timeout=90)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:12]}")
    return xml

def tap_any(xml, needles, prefer_bottom=False):
    for needle in needles:
        hits = []
        for n in nodes(xml):
            if n["pkg"] != "ru.mobile.slicer":
                continue
            blob = n["text"] or n["desc"]
            if blob and needle.lower() in blob.lower():
                hits.append(n)
        if not hits:
            continue
        n = sorted(hits, key=lambda z: z["y1"])[-1] if prefer_bottom else hits[0]
        x = (n["x1"] + n["x2"]) // 2
        y = (n["y1"] + n["y2"]) // 2
        sh("shell", "input", "tap", str(x), str(y))
        L(f"TAP {needle} -> {(n['text'] or n['desc'])[:80]} @{x},{y}")
        return needle
    L("MISS " + ",".join(needles))
    return None

def root_bounds(xml):
    m = re.search(r'<hierarchy[^>]*>\s*<node [^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        m = re.search(r'package="ru.mobile.slicer"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        return None
    return [int(m.group(i)) for i in range(1, 5)]

if log_path.exists():
    log_path.unlink()

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.5)
results["wm"] = sh("shell", "wm", "size").strip()
results["rotation"] = sh("shell", "settings", "get", "system", "user_rotation").strip()
results["accel"] = sh("shell", "settings", "get", "system", "accelerometer_rotation").strip()
L("WM " + results["wm"] + " rot=" + results["rotation"] + " accel=" + results["accel"])

sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.4)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(3.0)
xml = dump()
save("land_retry_start", xml)
results["start_pkg"] = pkg_ok(xml)
results["start_wh"] = root_bounds(xml)

tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.2)
xml = dump()
save("land_retry_print", xml)
results["print_labels"] = labels(xml)
results["camera_first"] = any(t in labels(xml) for t in ("Camera", "Камера"))

wh = root_bounds(xml) or [0, 0, 2400, 1080]
sw, shgt = wh[2], wh[3]
cx = sw // 2
for i in range(4):
    if any(t in labels(xml) for t in ("Camera", "Камера")):
        break
    sh("shell", "input", "swipe", str(cx), str(int(shgt * 0.80)), str(cx), str(int(shgt * 0.25)), "400")
    time.sleep(0.9)
    xml = dump()
    save(f"land_retry_scroll{i+1}", xml)
results["camera_after_scroll"] = any(t in labels(xml) for t in ("Camera", "Камера"))
results["scroll_labels"] = labels(xml)

if results["camera_after_scroll"] or results["camera_first"]:
    tap_any(xml, ("Камера", "Camera"))
    time.sleep(1.4)
    xml = dump()
    save("land_retry_camera", xml)
    results["camera_labels"] = labels(xml)
    results["wifi"] = any("Connect over Wi" in t or "Подключить по Wi" in t for t in labels(xml))
    results["watch_absent"] = ("Watch video" not in labels(xml)) and ("Смотреть видео" not in labels(xml))
    b = root_bounds(xml)
    results["dialog_bounds"] = b
    if b:
        results["dialog_w"] = b[2] - b[0]
        results["screen_w"] = sw
        results["ratio"] = round((b[2] - b[0]) / float(sw), 3)
        results["looks_540"] = abs((b[2] - b[0]) - 540) <= 8
    tap_any(xml, ("Close", "Закрыть"))
    time.sleep(0.5)

sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
time.sleep(0.8)
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.3)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2.2)
xml = dump()
save("land_retry_restored", xml)
results["restored_pkg"] = pkg_ok(xml)
(out / "land_retry.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("LAND124_DONE")
print(json.dumps(results, ensure_ascii=False, indent=2))
