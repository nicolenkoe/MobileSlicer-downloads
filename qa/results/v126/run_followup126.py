# -*- coding: utf-8 -*-
"""Follow-up independent QA v0.126: landscape, update, AMS, cloud close, second card tap."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\emu")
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
    png = sh("exec-out", "screencap", "-p", bin=True, timeout=90)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:14]}")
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

def joined(xml):
    return " | ".join(labels(xml))

def has_any(xml, needles):
    blob = joined(xml)
    return any(n.lower() in blob.lower() for n in needles)

def dismiss_loop():
    xml = dump()
    for _ in range(8):
        labs = labels(xml)
        blob = joined(xml)
        hit = False
        for lab in ("ПОНЯТНО", "Понятно", "GOT IT", "Got it"):
            if any(lab.lower() == t.lower() for t in labs):
                tap_match(xml, lab, any_pkg=True)
                time.sleep(0.7)
                hit = True
                break
        if not hit:
            break
        xml = dump()
    return xml

def ensure_app():
    xml = dismiss_loop()
    for _ in range(6):
        if pkg_ok(xml) and any(t in labels(xml) for t in ("Print", "Печать", "Model", "Модель")):
            return xml
        sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
        time.sleep(1.4)
        xml = dismiss_loop()
    return xml

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.4)

def swipe_up():
    xml = dump()
    m = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
    sw, shgt = (int(m.group(1)), int(m.group(2))) if m else (1080, 2400)
    cx = sw // 2
    sh("shell", "input", "swipe", str(cx), str(int(shgt * 0.75)), str(cx), str(int(shgt * 0.28)), "350")
    time.sleep(0.7)

def root_bounds(xml):
    m = re.search(r'<hierarchy[^>]*>\s*<node [^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not m:
        return None
    return [int(m.group(i)) for i in range(1, 5)]

def dialog_root_width(xml, title_needles):
    ns = [n for n in nodes(xml) if n["pkg"] == "ru.mobile.slicer"]
    title = None
    for n in ns:
        blob = (n["text"] or "") + " " + (n["desc"] or "")
        if any(t in blob for t in title_needles):
            title = n
            break
    if not title:
        return None
    cands = []
    rb = root_bounds(xml)
    sw = rb[2] if rb else 0
    for n in ns:
        w = n["x2"] - n["x1"]
        if n["x1"] <= title["x1"] and n["x2"] >= title["x2"] and n["y1"] <= title["y1"] and n["y2"] >= title["y2"]:
            if w < sw - 2 or n["x1"] > 0:
                cands.append(n)
    if not cands:
        return None
    dlg = max(cands, key=lambda z: (z["x2"] - z["x1"]) * (z["y2"] - z["y1"]))
    return {
        "bounds": [dlg["x1"], dlg["y1"], dlg["x2"], dlg["y2"]],
        "w_px": dlg["x2"] - dlg["x1"],
        "h_px": dlg["y2"] - dlg["y1"],
        "screen_w": sw,
        "ratio": round((dlg["x2"] - dlg["x1"]) / float(sw), 3) if sw else 0,
    }

if log_path.exists():
    log_path.unlink()

# restore portrait first
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "0")
time.sleep(0.8)
launch()
xml = ensure_app()
save("fu_start", xml)

# Update check
tap_any(xml, ("v0.126", "Check for updates", "Version 0.126"), prefer_bottom=False) or tap_any(xml, ("v0.126",))
time.sleep(6.5)
xml = dump()
save("fu_update", xml)
ublob = joined(xml)
results["update_labels"] = labels(xml)
results["update_pkg"] = pkg_ok(xml)
results["update_no_download"] = any(x in ublob for x in (
    "Nothing downloaded", "No download was started", "Ничего не скачано",
    "Update not required", "Up to date", "Обновление не требуется",
    "самая свежая", "latest",
))
results["update_offers_old"] = (("0.125" in ublob or "0.124" in ublob) and
    any(x in ublob for x in ("Download", "UPDATE NOW", "Обновить сейчас", "Скачать")) and "0.126" not in ublob)
tap_any(xml, ("OK", "ОК", "Close", "Закрыть", "Later", "Позже")) or sh("shell", "input", "keyevent", "4")
time.sleep(0.6)

# AMS
xml = ensure_app()
tap_any(xml, ("Prepare", "Подготовка"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_prepare", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.1)
    xml = dump()
    save("fu_ams", xml)
    results["ams_labels"] = labels(xml)
    results["ams_wifi"] = has_any(xml, ("Connect", "Подключение", "Wi"))
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "ОТМЕНА")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# Second tap on already selected disconnected card should open connect
xml = ensure_app()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_print", xml)
# selected is A1 №1 from previous run
tap_match(xml, "Bambu Lab A1 №1 · Not connected") or tap_match(xml, "Bambu Lab A1 №1")
time.sleep(1.1)
xml = dump()
save("fu_card_second", xml)
results["second_tap_labels"] = labels(xml)
results["second_tap_connect"] = has_any(xml, ("Connect ·", "Подключение", "Найти по Wi", "Find"))
if results["second_tap_connect"]:
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# Cloud close
xml = ensure_app()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(0.9)
xml = dump()
for _ in range(6):
    if has_any(xml, ("Internet and cloud", "Интернет и облако", "More", "Ещё")):
        break
    swipe_up()
    xml = dump()
save("fu_more_seek", xml)
if has_any(xml, ("More", "Ещё")) and not has_any(xml, ("Internet and cloud", "Интернет и облако")):
    tap_any(xml, ("More", "Ещё"))
    time.sleep(0.7)
    xml = dump()
    save("fu_more_open", xml)
if tap_any(xml, ("Internet and cloud", "Интернет и облако")):
    time.sleep(0.9)
    xml = dump()
    save("fu_cloud", xml)
    results["fu_cloud_labels"] = labels(xml)
    results["fu_cloud_width"] = dialog_root_width(xml, ("Internet and cloud", "Интернет и облако"))
    tap_any(xml, ("Close", "Закрыть"))
    time.sleep(0.6)
    xml = dump()
    save("fu_cloud_closed", xml)
    results["cloud_closed"] = pkg_ok(xml) and not has_any(xml, ("does not provide an official cloud login", "Официального облачного входа"))

# Portrait fullscreen orientation attempt
xml = ensure_app()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu_print_before_fs", xml)
rot = re.search(r'rotation="(\d+)"', xml)
results["port_rotation_before"] = rot.group(1) if rot else "?"
results["port_bounds_before"] = root_bounds(xml)
results["port_skip_visible"] = has_any(xml, ("Skip object", "Пропустить объект"))
if not has_any(xml, ("Camera", "Камера")):
    for _ in range(5):
        swipe_up()
        xml = dump()
        if has_any(xml, ("Camera", "Камера")):
            break
if tap_any(xml, ("Камера", "Camera")):
    time.sleep(1.2)
    xml = dump()
    save("fu_port_camera", xml)
    results["port_camera_labels"] = labels(xml)
    results["port_expand_visible"] = has_any(xml, ("Expand video", "Развернуть видео", "Watch video", "Смотреть видео", "Live video", "Видео в реальном времени"))
    if results["port_expand_visible"]:
        tap_any(xml, ("Развернуть видео на весь экран", "Expand video to full screen", "⛶"))
        time.sleep(1.3)
        xml = dump()
        save("fu_port_expanded", xml)
        rot = re.search(r'rotation="(\d+)"', xml)
        results["port_expand_rotation"] = rot.group(1) if rot else "?"
        results["port_expand_bounds"] = root_bounds(xml)
        sh("shell", "input", "keyevent", "4")
        time.sleep(0.8)
        xml = dump()
        save("fu_port_collapsed", xml)
        rot = re.search(r'rotation="(\d+)"', xml)
        results["port_collapse_rotation"] = rot.group(1) if rot else "?"
    else:
        results["port_expand_blocked"] = True
        tap_any(xml, ("Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")
        time.sleep(0.5)

# Landscape retry
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.6)
# do NOT am start after rotation if it resets; launch only if needed
xml = dump()
rot = re.search(r'rotation="(\d+)"', xml)
results["land_xml_rotation_before"] = rot.group(1) if rot else "?"
if results["land_xml_rotation_before"] != "1":
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.2)
    xml = dump()
if not pkg_ok(xml):
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.0)
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.2)
    xml = dump()
xml = ensure_app()
rot = re.search(r'rotation="(\d+)"', xml)
results["land_xml_rotation"] = rot.group(1) if rot else "?"
results["land_root"] = root_bounds(xml)
save("land_ok_start", xml)
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.1)
xml = dump()
save("land_ok_print", xml)
results["land_print_labels"] = labels(xml)
results["land_farm"] = has_any(xml, ("Farm", "Ферма"))
results["land_refresh_first"] = has_any(xml, ("Refresh farm", "Обновить ферму"))
for i in range(5):
    if has_any(xml, ("Camera", "Камера")):
        break
    swipe_up()
    xml = dump()
    save(f"land_ok_scroll{i+1}", xml)
results["land_camera_after_scroll"] = has_any(xml, ("Camera", "Камера"))
if results["land_camera_after_scroll"]:
    tap_any(xml, ("Камера", "Camera"))
    time.sleep(1.2)
    xml = dump()
    save("land_ok_camera", xml)
    results["land_camera_labels"] = labels(xml)
    results["land_wifi"] = has_any(xml, ("Connect over Wi", "Подключить по Wi"))
    results["land_watch"] = has_any(xml, ("Watch video", "Смотреть видео"))
    results["land_camera_width"] = dialog_root_width(xml, ("Camera", "Камера"))
    results["land_expand_visible"] = has_any(xml, ("Expand video", "Развернуть видео", "Watch video", "Смотреть видео", "Live video", "Видео в реальном времени"))
    results["land_skip_visible"] = has_any(xml, ("Skip object", "Пропустить объект"))
    if results["land_expand_visible"]:
        tap_any(xml, ("Развернуть видео на весь экран", "Expand video to full screen", "⛶"))
        time.sleep(1.3)
        xml = dump()
        save("land_ok_expanded", xml)
        rot = re.search(r'rotation="(\d+)"', xml)
        results["land_expand_rotation"] = rot.group(1) if rot else "?"
        results["land_expand_bounds"] = root_bounds(xml)
        sh("shell", "input", "keyevent", "4")
        time.sleep(0.8)
        xml = dump()
        save("land_ok_collapsed", xml)
        rot = re.search(r'rotation="(\d+)"', xml)
        results["land_collapse_rotation"] = rot.group(1) if rot else "?"
    else:
        results["land_expand_blocked"] = True
        tap_any(xml, ("Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")

# restore
sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
time.sleep(0.8)
launch()
xml = dismiss_loop()
save("fu_restored", xml)

# camera widths from existing dumps
widths = {}
for name in [
    "default_camera", "c280_f10_camera", "c280_f13_camera", "c320_f10_camera",
    "c320_f13_camera", "c320_f15_camera", "fold600_camera", "land_ok_camera",
    "cloud_panel", "fold600_cloud", "fu_cloud",
]:
    p = out / f"{name}.xml"
    if not p.exists():
        continue
    xml = p.read_text(encoding="utf-8")
    titles = ("Camera", "Камера") if "camera" in name else ("Internet and cloud", "Интернет и облако")
    widths[name] = dialog_root_width(xml, titles)
results["dialog_widths"] = widths
(out / "followup.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
(out / "camera_width.json").write_text(json.dumps(widths, ensure_ascii=False, indent=2), encoding="utf-8")
L("FOLLOWUP126_DONE")
print(json.dumps({k: results[k] for k in results if k not in ("update_labels", "ams_labels", "second_tap_labels", "fu_cloud_labels", "land_print_labels", "land_camera_labels")}, ensure_ascii=False, indent=2))
