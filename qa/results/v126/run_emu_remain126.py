# -*- coding: utf-8 -*-
"""Continue independent emulator QA v0.126 after Handy/Play Store stall."""
import json, re, time
from pathlib import Path

src = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\run_emu_qa126.py").read_text(encoding="utf-8")
helper = src.split("if log_path.exists():")[0]
ns = {}
exec(helper, ns)
globals().update(ns)

def ori_snapshot(tag):
    xml = dump()
    rot = re.search(r'rotation="(\d+)"', xml)
    rb = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
    rec = {
        "tag": tag,
        "xml_rotation": rot.group(1) if rot else "?",
        "user_rotation": sh("shell", "settings", "get", "system", "user_rotation").strip(),
        "wm": sh("shell", "wm", "size").strip(),
        "bounds": [int(rb.group(1)), int(rb.group(2))] if rb else None,
        "pkg": pkg_ok(xml),
        "expand_btn": has_any(xml, ("Expand video", "Развернуть видео", "Collapse video", "Свернуть видео")),
        "live": has_any(xml, ("Live video", "Видео в реальном времени", "Watch video", "Смотреть видео")),
        "wifi_gate": wifi_action(xml),
        "labels": labels(xml)[:24],
    }
    save(tag, xml)
    L("ORI " + json.dumps({k: rec[k] for k in rec if k != "labels"}, ensure_ascii=False))
    return rec, xml

def try_fullscreen_orientation(tag):
    before, _ = ori_snapshot(tag + "_before")
    xml = open_print()
    if not any(t in labels(xml) for t in ("Camera", "Камера")):
        xml, _ = scroll_until(("Camera", "Камера"), tag + "_camscroll", max_swipes=6)
    opened = bool(tap_any(xml, ("Камера", "Camera")))
    time.sleep(1.3)
    cam, xml = ori_snapshot(tag + "_camera")
    rec = {
        "opened": opened,
        "before": before,
        "camera": cam,
        "wifi_gate": cam.get("wifi_gate"),
        "live": cam.get("live"),
        "expand_btn": cam.get("expand_btn"),
        "blocked": True,
        "reason": "",
    }
    if cam.get("expand_btn") or cam.get("live"):
        tap_any(xml, ("Развернуть видео на весь экран", "Expand video to full screen", "⛶", "Развернуть видео"))
        time.sleep(1.4)
        xml = dismiss_loop()
        after, xml = ori_snapshot(tag + "_expanded")
        rec["expanded"] = after
        rec["blocked"] = False
        rec["rotation_changed"] = after.get("xml_rotation") != before.get("xml_rotation")
        rec["bounds_changed"] = after.get("bounds") != before.get("bounds")
        tap_any(xml, ("Свернуть видео", "Collapse video", "⛶")) or back()
        time.sleep(0.8)
        collapsed, _ = ori_snapshot(tag + "_collapsed")
        rec["collapsed"] = collapsed
        rec["collapse_kept_rotation"] = collapsed.get("xml_rotation") == before.get("xml_rotation")
        tap_any(dump(), ("Close", "Закрыть")) or back()
    else:
        rec["reason"] = "no CameraStage/expand: wifi gate or no live preview"
        tap_any(xml, ("Close", "Закрыть")) or back()
        time.sleep(0.4)
    L("FS_ORI " + tag + " " + json.dumps({k: rec[k] for k in rec if k not in ("before", "camera", "expanded", "collapsed")}, ensure_ascii=False))
    return rec

L("REMAIN126_START")
reset_wm()
launch()
xml = dismiss_loop()
xml = ensure_app()
save("remain_start", xml)
results = {}
results["pkg"] = pkg_ok(xml)
results["skip_on_print"] = False

# close leftover dialogs
if has_any(xml, ("Internet and cloud", "My printers", "Close", "Закрыть")) and not any(t in labels(xml) for t in ("Farm", "Print")):
    tap_any(xml, ("Close", "Закрыть")) or back()
    time.sleep(0.5)

xml = open_print()
save("remain_print", xml)
results["skip_on_print"] = has_any(xml, ("Skip object", "Пропустить объект"))
results["farm"] = has_any(xml, farm_needles())
results["camera_default"] = open_camera_gate("default")

# fullscreen orientation attempt portrait
results["fs_ori_portrait"] = try_fullscreen_orientation("fs_port")
results["skip_after_camera"] = has_any(dump(), ("Skip object", "Пропустить объект"))

xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.8)
xml = dump()
if not any(t in labels(xml) for t in ("Camera", "Камера")):
    xml, _ = scroll_until(("Camera", "Камера"), "wifi_cam")
if tap_any(xml, ("Камера", "Camera")):
    time.sleep(1.1)
    xml = dump()
    if wifi_action(xml):
        tap_any(xml, ("Подключить по Wi", "Connect over Wi", "Connect via Wi", "Connect"))
        time.sleep(1.2)
        xml = dump()
        save("wifi_dialog", xml)
        results["wifi_dialog_labels"] = labels(xml)
        tap_any(xml, ("ОТМЕНА", "Отмена", "CANCEL", "Cancel", "Закрыть", "Close")) or back()
        time.sleep(0.6)

xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.9)
xml = dump()
if not any(t in labels(xml) for t in ("Файлы", "Files")):
    xml, _ = scroll_until(("Файлы", "Files"), "files")
if tap_any(xml, ("Файлы", "Files", "Printer files")):
    time.sleep(1.2)
    xml = dump()
    save("files_gate", xml)
    results["files_labels"] = labels(xml)
    tap_any(xml, ("ОТМЕНА", "Отмена", "CANCEL", "Cancel", "Закрыть", "Close")) or back()
    time.sleep(0.5)

xml = dump()
if tap_any(xml, ("App settings", "Настройки приложения", "⚙")):
    time.sleep(0.9)
    xml = dump()
    save("settings", xml)
    results["settings_labels"] = labels(xml)
    if tap_any(xml, ("Theme", "Тема")):
        time.sleep(0.8)
        xml = dump()
        save("theme", xml)
        results["theme_labels"] = labels(xml)
        tap_any(xml, ("Close", "Закрыть", "CANCEL", "Отмена", "Bambu")) or back()
        time.sleep(0.5)
        xml = dump()
        if not any(t in labels(xml) for t in ("Language", "Язык", "App settings", "Настройки приложения")):
            tap_any(xml, ("App settings", "Настройки приложения", "⚙"))
            time.sleep(0.7)
            xml = dump()
    tap_any(xml, ("Close", "Закрыть")) or back()

xml = dump()
nav(xml, ("Prepare", "Подготовка"))
time.sleep(1.0)
xml = dump()
save("prepare2", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.0)
    xml = dump()
    save("ams", xml)
    results["ams_labels"] = labels(xml)
    back()
    time.sleep(0.5)

xml = dump()
nav(xml, ("Print", "Печать", "Model", "Модель"))
time.sleep(0.7)
xml = dump()
upd = tap_any(xml, ("v0.126", "Check for updates", "Version 0.126", "Проверить обновления"))
if not upd:
    tap_any(xml, ("v0.126",))
time.sleep(6.0)
xml = dump()
save("update_check", xml)
results["update_labels"] = labels(xml)
ublob = joined(xml)
results["update_no_download"] = any(x in ublob for x in (
    "Nothing downloaded", "No download was started", "Ничего не скачано",
    "Update not required", "Up to date", "Обновление не требуется", "самая свежая",
)) or ("latest" in ublob.lower())
results["update_offers_old"] = (("0.125" in ublob or "0.124" in ublob) and
    ("Download" in ublob or "UPDATE NOW" in ublob or "Обновить сейчас" in ublob or "Скачать" in ublob)
    and "0.126" not in ublob)
tap_any(xml, ("OK", "ОК", "Close", "Закрыть", "Later", "Позже", "LATER")) or back()
time.sleep(0.5)

cover = []
for w in (280, 320):
    for font in (1.0, 1.3):
        tag = f"c{w}_f{str(font).replace('.', '')}"
        L("COVER " + tag)
        set_cover(w, font)
        launch()
        xml = dismiss_loop()
        xml = ensure_app()
        save(f"{tag}_start", xml)
        rec, _ = inspect_farm(tag)
        rec["camera"] = open_camera_gate(tag)
        rec["tag"] = tag
        rec["w"] = w
        rec["font"] = font
        rec["start_ok"] = pkg_ok(xml)
        rec["wm"] = sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip()
        rec["nav_print"] = any(t in rec.get("print0", []) for t in ("Print", "Печать"))
        rec["clip_nav"] = not rec["nav_print"]
        rec["skip_visible"] = rec.get("skip_visible")
        cover.append(rec)
results["cover"] = cover

set_cover(320, 1.5)
launch()
xml = dismiss_loop()
xml = ensure_app()
save("c320_f15_start", xml)
results["c320_f15_farm"], _ = inspect_farm("c320_f15")
results["c320_f15"] = open_camera_gate("c320_f15")

set_fold(1.3)
launch()
xml = dismiss_loop()
xml = ensure_app()
save("fold600_start", xml)
results["fold600_farm"], _ = inspect_farm("fold600")
results["fold600"] = open_camera_gate("fold600")
nav(dump(), ("Model", "Модель"))
time.sleep(0.9)
xml = dump()
save("fold600_model", xml)
results["fold600_model"] = labels(xml)
xml = open_print()
xml, _ = scroll_until(more_needles() + cloud_needles(), "fold600_more")
if has_any(xml, more_needles()) and not has_any(xml, cloud_needles()):
    tap_any(xml, more_needles())
    time.sleep(0.7)
    xml = dump()
if tap_any(xml, cloud_needles()):
    time.sleep(0.9)
    xml = dump()
    save("fold600_cloud", xml)
    results["fold600_cloud"] = labels(xml)
    results["fold600_cloud_metrics"] = camera_dialog_metrics(xml)
    tap_any(xml, ("Close", "Закрыть")) or back()

# Landscape: set rotation, do NOT am start afterwards if it resets
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.6)
xml = dump()
if not pkg_ok(xml):
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.0)
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.2)
xml = ensure_app()
save("land_start", xml)
results["land_wm"] = sh("shell", "wm", "size").strip()
results["land_rotation"] = sh("shell", "settings", "get", "system", "user_rotation").strip()
xml = dump()
rot = re.search(r'rotation="(\d+)"', xml)
results["land_xml_rotation"] = rot.group(1) if rot else "?"
rb = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
results["land_bounds"] = [int(rb.group(1)), int(rb.group(2))] if rb else None
nav(xml, ("Print", "Печать"))
time.sleep(1.0)
xml = dump()
save("land_print", xml)
results["land_print"] = labels(xml)
results["land_farm"], _ = inspect_farm("land")
results["land_camera"] = open_camera_gate("land")
results["fs_ori_landscape"] = try_fullscreen_orientation("fs_land")

sh("shell", "settings", "put", "system", "user_rotation", "0")
reset_wm()
launch()
xml = dismiss_loop()
save("99_restored", xml)

crash = sh("logcat", "-d", "-t", "400", "AndroidRuntime:E", "*:S")
(out / "crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
(out / "remain_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("REMAIN126_DONE")
print("OK")
