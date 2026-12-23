# -*- coding: utf-8 -*-
"""Last emulator checks: recover picker, select-all, Fold-width camera."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v120\emu")
log_path = out / "last_log.txt"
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
    ts = [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]
    ds = [m.group(1) for m in re.finditer(r'content-desc="([^"]*)"', xml) if m.group(1)]
    return ts + ds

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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:12]}")
    return xml

def tap_xy(x, y):
    sh("shell", "input", "tap", str(int(x)), str(int(y)))

def tap_match(xml, needle, pkg="ru.mobile.slicer", exact=False, prefer_bottom=False, any_pkg=False):
    hits = []
    for n in nodes(xml):
        if not any_pkg and pkg and n["pkg"] != pkg:
            continue
        blob = n["text"] or n["desc"]
        if not blob:
            continue
        ok = (blob == needle) if exact else (needle.lower() in blob.lower())
        if ok:
            hits.append(n)
    if not hits:
        L("MISS " + needle)
        return False
    n = sorted(hits, key=lambda z: z["y1"])[-1] if prefer_bottom else hits[0]
    x = (n["x1"] + n["x2"]) // 2
    y = (n["y1"] + n["y2"]) // 2
    tap_xy(x, y)
    L(f"TAP {needle} -> {(n['text'] or n['desc'])[:80]} @{x},{y}")
    return True

def tap_any(xml, needles, **kw):
    for needle in needles:
        if tap_match(xml, needle, **kw):
            return needle
    return None

def joined(xml):
    return " | ".join(labels(xml))

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.3)
    sh("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(0.3)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.2)

if log_path.exists():
    log_path.unlink()

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
# leave picker if still open
sh("shell", "input", "keyevent", "4")
time.sleep(0.4)
launch()
xml = dump()
save("l00_relaunch", xml)
results["relaunch_pkg"] = pkg_ok(xml)
results["model_loaded"] = "cube20" in joined(xml).lower()

# copies: increase count and place
if tap_any(xml, ("Копии",)):
    time.sleep(0.8)
    xml = dump()
    save("l01_copies", xml)
    tap_any(xml, ("Увеличить Количество",))
    time.sleep(0.4)
    xml = dump()
    tap_any(xml, ("Сохранить копии и разместить на столе", "Авторасстановка"))
    time.sleep(1.2)
    xml = dump()
    save("l02_copied", xml)
    results["after_copy_labels"] = labels(xml)[:40]
    # object menu / chooser
    opened = tap_any(xml, ("Выбрать объекты", "Меню объекта", "⋮", "Объект"))
    time.sleep(0.8)
    xml = dump()
    save("l03_objmenu", xml)
    results["obj_labels"] = labels(xml)
    if "Все" not in labels(xml):
        tap_any(xml, ("Ещё",))
        time.sleep(0.6)
        xml = dump()
        save("l04_more", xml)
        results["more_labels"] = labels(xml)
        # long-press? try choose via heading
        tap_any(xml, ("Выбрать объекты", "Выбор объектов"))
        time.sleep(0.6)
        xml = dump()
        save("l05_select", xml)
    results["select_labels"] = labels(xml)
    results["all_visible"] = ("Все" in labels(xml)) or any(t == "Все" for t in labels(xml))
    if results["all_visible"]:
        tap_any(xml, ("Все",), exact=True)
        time.sleep(0.6)
        xml = dump()
        save("l06_all", xml)
        results["all_after"] = labels(xml)[:25]
    else:
        tap_any(xml, ("ОТМЕНА", "Отмена", "Закрыть"))
        time.sleep(0.4)
else:
    results["all_visible"] = False

# Fold width 600dp font 1.3 camera
sh("shell", "wm", "density", "160")
sh("shell", "wm", "size", "600x900")
sh("shell", "settings", "put", "system", "font_scale", "1.3")
time.sleep(1.0)
launch()
xml = dump()
save("l10_fold600", xml)
tap_any(xml, ("Печать", "Print"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("l11_fold600_print", xml)
results["fold600_print"] = labels(xml)
tap_any(xml, ("Камера", "Camera"))
time.sleep(1.1)
xml = dump()
save("l12_fold600_camera", xml)
results["fold600_camera"] = labels(xml)
cj = joined(xml)
results["fold600_watch"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
results["fold600_wifi"] = "Подключить по Wi" in cj
tap_any(xml, ("Закрыть", "Close"))
time.sleep(0.4)

# landscape phone smoke camera
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "wm", "user-rotation", "lock", "1")
time.sleep(0.8)
launch()
xml = dump()
save("l20_land", xml)
results["land_labels"] = labels(xml)[:20]
tap_any(xml, ("Печать", "Print"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("l21_land_print", xml)
tap_any(xml, ("Камера", "Camera"))
time.sleep(1.1)
xml = dump()
save("l22_land_camera", xml)
results["land_camera"] = labels(xml)
results["land_watch"] = ("Смотреть видео" in joined(xml)) or ("Watch video" in joined(xml))
results["land_wifi"] = "Подключить по Wi" in joined(xml)
tap_any(xml, ("Закрыть", "Close"))

# restore portrait
sh("shell", "wm", "user-rotation", "lock", "0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "1")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
launch()
xml = dump()
save("l99_final", xml)
results["final_pkg"] = pkg_ok(xml)
(out / "last_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("LAST_DONE")
print(json.dumps({k: results[k] for k in results if "label" not in k and k not in ("fold600_print", "fold600_camera", "land_camera", "select_labels", "obj_labels", "more_labels", "after_copy_labels", "all_after", "land_labels")}, ensure_ascii=False, indent=2))
