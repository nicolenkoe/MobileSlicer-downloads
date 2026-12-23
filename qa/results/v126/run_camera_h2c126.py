# -*- coding: utf-8 -*-
"""H2C-selected camera gate, width, orientation attempt. Independent QA v0.126."""
import json, re, time
from pathlib import Path

src = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\run_emu_qa126.py").read_text(encoding="utf-8")
helper = src.split("if log_path.exists():")[0]
ns = {}
exec(helper, ns)
globals().update(ns)

log_path = out / "camera_h2c_log.txt"
if log_path.exists():
    log_path.unlink()

def root_info(xml):
    rot = re.search(r'rotation="(\d+)"', xml)
    rb = re.search(r'<hierarchy[^>]*>\s*<node [^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    if not rb:
        rb = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
        bounds = [int(rb.group(1)), int(rb.group(2))] if rb else None
    else:
        bounds = [int(rb.group(3)), int(rb.group(4))]
    return {
        "xml_rotation": rot.group(1) if rot else "?",
        "user_rotation": sh("shell", "settings", "get", "system", "user_rotation").strip(),
        "wm": sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip(),
        "bounds": bounds,
    }

def dialog_root_width(xml, title_needles):
    ns_ = [n for n in nodes(xml) if n["pkg"] == "ru.mobile.slicer"]
    title = None
    for n in ns_:
        blob = (n["text"] or "") + " " + (n["desc"] or "")
        if any(t in blob for t in title_needles):
            title = n
            break
    if not title:
        return None
    info = root_info(xml)
    sw = info["bounds"][0] if info["bounds"] else screen_size()[0]
    cands = []
    for n in ns_:
        w = n["x2"] - n["x1"]
        if n["x1"] <= title["x1"] and n["x2"] >= title["x2"] and n["y1"] <= title["y1"] and n["y2"] >= title["y2"]:
            if w < sw - 2 or n["x1"] > 0:
                cands.append(n)
    if not cands:
        return None
    dlg = max(cands, key=lambda z: (z["x2"] - z["x1"]) * (z["y2"] - z["y1"]))
    dens = density()
    dw = dlg["x2"] - dlg["x1"]
    return {
        "bounds": [dlg["x1"], dlg["y1"], dlg["x2"], dlg["y2"]],
        "w_px": dw,
        "h_px": dlg["y2"] - dlg["y1"],
        "w_dp": round(dw / (dens / 160.0), 1),
        "screen_w": sw,
        "ratio": round(dw / float(sw), 3) if sw else 0,
        "title": title["text"] or title["desc"],
    }

def select_h2c():
    xml = open_print()
    # already H2C?
    labs = labels(xml)
    if any(t.startswith("Bambu Lab H2C") for t in labs[:8]) or (labs and "Bambu Lab H2C" in labs[4:8]):
        # header may still be Anycubic; tap farm card
        pass
    if not tap_match(xml, "Bambu Lab H2C · Not connected") and not tap_match(xml, "Bambu Lab H2C"):
        xml, _ = scroll_until(("Bambu Lab H2C",), "h2cseek", max_swipes=4)
        tap_match(xml, "Bambu Lab H2C")
    time.sleep(1.0)
    xml = dump()
    # if connect dialog opened, cancel
    if has_any(xml, ("Connect ·", "Подключение", "CANCEL", "CONNECT")):
        tap_any(xml, ("CANCEL", "Cancel", "ОТМЕНА")) or back()
        time.sleep(0.5)
        xml = dump()
    save("sel_h2c", xml)
    return xml

def open_camera_h2c(tag):
    xml = open_print()
    save(tag + "_print", xml)
    rec = {"header": labels(xml)[:8], "skip": has_any(xml, ("Skip object", "Пропустить объект"))}
    if not any(t in labels(xml) for t in ("Camera", "Камера")):
        xml, found = scroll_until(("Camera", "Камера"), tag + "_camscroll", max_swipes=8)
        rec["scrolled"] = found
    rec["camera_btn"] = any(t in labels(xml) for t in ("Camera", "Камера"))
    rec["root"] = root_info(xml)
    if rec["camera_btn"]:
        tap_any(xml, ("Камера", "Camera"))
        time.sleep(1.6)
        xml = dump()
        save(tag + "_camera", xml)
        rec["camera_labels"] = labels(xml)
        rec["reason"] = has_any(xml, ("First connect the printer over Wi", "Сначала подключите принтер по Wi"))
        rec["wifi"] = wifi_action(xml)
        rec["close"] = any(t in labels(xml) for t in ("Close", "Закрыть"))
        rec["watch"] = has_any(xml, ("Watch video", "Смотреть видео"))
        rec["expand"] = has_any(xml, ("Expand video", "Развернуть видео", "Collapse video", "Свернуть видео"))
        rec["live"] = has_any(xml, ("Live video", "Видео в реальном времени"))
        rec["width"] = dialog_root_width(xml, ("Camera", "Камера"))
        rec["root_camera"] = root_info(xml)
        rec["pkg"] = pkg_ok(xml)
        # orientation attempt
        before_rot = rec["root_camera"]["xml_rotation"]
        if rec["expand"] or rec["live"] or rec["watch"]:
            tap_any(xml, ("Развернуть видео на весь экран", "Expand video to full screen", "⛶"))
            time.sleep(1.3)
            xml2 = dump()
            save(tag + "_expanded", xml2)
            rec["expanded_root"] = root_info(xml2)
            rec["rotation_changed"] = rec["expanded_root"]["xml_rotation"] != before_rot
            back()
            time.sleep(0.7)
            xml3 = dump()
            save(tag + "_collapsed", xml3)
            rec["collapsed_root"] = root_info(xml3)
            rec["fs_blocked"] = False
        else:
            rec["fs_blocked"] = True
            rec["fs_reason"] = "no live preview / expand; CameraStage not created"
        tap_any(xml, ("Close", "Закрыть")) or back()
        time.sleep(0.5)
    L("H2C_CAM " + tag + " " + json.dumps({k: rec[k] for k in rec if k != "camera_labels"}, ensure_ascii=False))
    return rec

results = {}
reset_wm()
launch()
xml = dismiss_loop()
xml = ensure_app()
save("h2c_start", xml)
select_h2c()
results["default"] = open_camera_h2c("h2c_default")

# Connect action from camera dialog
xml = open_print()
if not any(t in labels(xml) for t in ("Camera", "Камера")):
    xml, _ = scroll_until(("Camera", "Камера"), "h2c_wifi_cam")
if tap_any(xml, ("Камера", "Camera")):
    time.sleep(1.4)
    xml = dump()
    save("h2c_camera_before_connect", xml)
    if wifi_action(xml):
        tap_any(xml, ("Connect over Wi", "Подключить по Wi"))
        time.sleep(1.2)
        xml = dump()
        save("h2c_wifi_dialog", xml)
        results["wifi_dialog"] = labels(xml)
        tap_any(xml, ("CANCEL", "Cancel", "ОТМЕНА", "Отмена")) or back()
        time.sleep(0.5)

# Files + AMS with H2C
xml = open_print()
if not any(t in labels(xml) for t in ("Files", "Файлы")):
    xml, _ = scroll_until(("Files", "Файлы"), "h2c_files")
if tap_any(xml, ("Файлы", "Files")):
    time.sleep(1.2)
    xml = dump()
    save("h2c_files", xml)
    results["files_labels"] = labels(xml)
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "ОТМЕНА")) or back()
    time.sleep(0.5)

xml = dump()
nav(xml, ("Prepare", "Подготовка"))
time.sleep(1.0)
xml = dump()
save("h2c_prepare", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.1)
    xml = dump()
    save("h2c_ams", xml)
    results["ams_labels"] = labels(xml)
    back()
    time.sleep(0.5)

# Cover camera with H2C
for w, font, tag in (
    (280, 1.0, "h2c_c280_f10"),
    (280, 1.3, "h2c_c280_f13"),
    (320, 1.0, "h2c_c320_f10"),
    (320, 1.3, "h2c_c320_f13"),
    (320, 1.5, "h2c_c320_f15"),
):
    set_cover(w, font)
    launch()
    xml = dismiss_loop()
    xml = ensure_app()
    select_h2c()
    results[tag] = open_camera_h2c(tag)

set_fold(1.3)
launch()
xml = dismiss_loop()
xml = ensure_app()
select_h2c()
results["h2c_fold600"] = open_camera_h2c("h2c_fold600")
save("h2c_fold600_print", dump())

# Landscape: set rotation, avoid am start if possible
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "0")
time.sleep(0.6)
launch()
xml = ensure_app()
select_h2c()
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.8)
xml = dump()
info = root_info(xml)
results["land_before"] = info
if info["xml_rotation"] != "1":
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.4)
    xml = dump()
    info = root_info(xml)
    results["land_retry"] = info
if not pkg_ok(xml):
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(1.8)
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.4)
    xml = dump()
save("h2c_land_start", xml)
results["land_start"] = root_info(xml)
results["h2c_land"] = open_camera_h2c("h2c_land")

# restore
sh("shell", "settings", "put", "system", "user_rotation", "0")
reset_wm()
launch()
xml = dismiss_loop()
save("h2c_restored", xml)
results["restored"] = root_info(xml)
(out / "camera_h2c.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("CAMERA_H2C_DONE")
print("OK")
