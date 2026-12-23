# -*- coding: utf-8 -*-
"""Capture default-size English camera gate; tap Russian leftover label if needed."""
import os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v121\emu")

def sh(*a, bin=False, timeout=50):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def labels(xml):
    ts = [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]
    ds = [m.group(1) for m in re.finditer(r'content-desc="([^"]*)"', xml) if m.group(1)]
    return ts + ds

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
            "x1": int(b.group(1)), "y1": int(b.group(2)), "x2": int(b.group(3)), "y2": int(b.group(4)),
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
    print("SAVE", name, labels(xml)[:12], flush=True)
    return xml

def tap_any(xml, needles):
    for needle in needles:
        for n in nodes(xml):
            if n["pkg"] != "ru.mobile.slicer":
                continue
            blob = n["text"] or n["desc"]
            if blob and needle.lower() in blob.lower():
                x = (n["x1"] + n["x2"]) // 2
                y = (n["y1"] + n["y2"]) // 2
                sh("shell", "input", "tap", str(x), str(y))
                print("TAP", needle, blob, x, y, flush=True)
                return True
    print("MISS", needles, flush=True)
    return False

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
time.sleep(0.6)
sh("shell", "am", "force-stop", "ru.mobile.slicer")
time.sleep(0.3)
sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
time.sleep(2.3)
xml = dump()
save("en_default_start", xml)
tap_any(xml, ("Print", "Печать"))
time.sleep(1.0)
xml = dump()
save("en_default_print", xml)
tap_any(xml, ("Camera", "Камера"))
time.sleep(1.2)
xml = dump()
save("en_default_camera", xml)
print("WATCH", "Watch video" in " | ".join(labels(xml)))
print("CONNECT", any("Connect" in t and "Wi" in t for t in labels(xml)))
tap_any(xml, ("Connect over Wi", "Connect via Wi", "Connect"))
time.sleep(1.1)
xml = dump()
save("en_default_wifi", xml)
print("FIND_EN", any("Find on network" in t for t in labels(xml)))
print("FIND_RU", any("Найти" in t for t in labels(xml)))
print("OK")
