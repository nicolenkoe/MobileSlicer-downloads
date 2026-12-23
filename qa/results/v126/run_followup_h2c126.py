# -*- coding: utf-8 -*-
"""Follow-up: files/AMS after dismissing leftover dialog; landscape camera with rotation=1."""
import json, re, time
from pathlib import Path

src = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\run_followup126.py").read_text(encoding="utf-8")
helper = src.split("if log_path.exists():")[0]
ns = {}
exec(helper, ns)
globals().update(ns)
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\emu")
log_path = out / "followup_h2c_log.txt"
if log_path.exists():
    log_path.unlink()

def root_info(xml):
    rot = re.search(r'rotation="(\d+)"', xml)
    rb = re.search(r'bounds="\[0,0\]\[(\d+),(\d+)\]"', xml)
    return {
        "xml_rotation": rot.group(1) if rot else "?",
        "user_rotation": sh("shell", "settings", "get", "system", "user_rotation").strip(),
        "bounds": [int(rb.group(1)), int(rb.group(2))] if rb else None,
        "wm": sh("shell", "wm", "size").strip(),
    }

results = {}
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
time.sleep(0.7)
launch()
xml = ensure_app()
# dismiss leftover dialogs
for _ in range(4):
    if has_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "OK", "ОК")) and not any(t in labels(xml) for t in ("Farm", "Print", "Model")):
        tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "OK")) or sh("shell", "input", "keyevent", "4")
        time.sleep(0.5)
        xml = dump()
    else:
        break
save("fu2_start", xml)

tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
if not has_any(xml, ("Bambu Lab H2C",)):
    pass
tap_match(xml, "Bambu Lab H2C · Not connected") or tap_match(xml, "Bambu Lab H2C")
time.sleep(0.9)
xml = dump()
if has_any(xml, ("Connect ·", "CONNECT", "CANCEL")):
    tap_any(xml, ("CANCEL", "Cancel")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)
    xml = dump()
save("fu2_print", xml)
results["skip_visible"] = has_any(xml, ("Skip object", "Пропустить объект"))

# Files
for i in range(6):
    if has_any(xml, ("Файлы", "Files")):
        break
    swipe_up()
    xml = dump()
save("fu2_files_seek", xml)
if tap_any(xml, ("Файлы", "Files")):
    time.sleep(1.3)
    xml = dump()
    save("fu2_files", xml)
    results["files_labels"] = labels(xml)
    results["files_wifi"] = has_any(xml, ("Connect", "Wi", "Подключ"))
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть", "ОТМЕНА")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# AMS
xml = ensure_app()
tap_any(xml, ("Prepare", "Подготовка"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu2_prepare", xml)
if tap_any(xml, ("AMS", "spools", "катушк")):
    time.sleep(1.2)
    xml = dump()
    save("fu2_ams", xml)
    results["ams_labels"] = labels(xml)
    results["ams_action"] = has_any(xml, ("Connect", "Wi", "Подключ", "Close", "Закрыть"))
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# second tap selected disconnected card
xml = ensure_app()
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("fu2_print2", xml)
tap_match(xml, "Bambu Lab H2C · Not connected") or tap_match(xml, "Bambu Lab H2C")
time.sleep(1.1)
xml = dump()
save("fu2_card_second", xml)
results["second_tap_labels"] = labels(xml)
results["second_tap_connect"] = has_any(xml, ("Connect ·", "Подключение", "Найти по Wi", "Find"))
if results["second_tap_connect"]:
    tap_any(xml, ("CANCEL", "Cancel", "Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# Landscape camera
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.8)
xml = dump()
if root_info(xml)["xml_rotation"] != "1":
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.3)
    xml = dump()
if not pkg_ok(xml):
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(1.8)
    sh("shell", "settings", "put", "system", "user_rotation", "1")
    time.sleep(1.3)
    xml = dump()
xml = ensure_app()
results["land_root"] = root_info(xml)
save("land_ok_start", xml)
tap_any(xml, ("Print", "Печать"), prefer_bottom=True)
time.sleep(1.0)
xml = dump()
save("land_ok_print", xml)
results["land_print"] = root_info(xml)
results["land_farm"] = has_any(xml, ("Farm", "Ферма"))
results["land_skip"] = has_any(xml, ("Skip object", "Пропустить объект"))
for i in range(6):
    if has_any(xml, ("Camera", "Камера")):
        break
    swipe_up()
    xml = dump()
    save(f"land_ok_scroll{i+1}", xml)
results["land_camera_found"] = has_any(xml, ("Camera", "Камера"))
results["land_after_scroll"] = root_info(xml)
if results["land_camera_found"]:
    tap_any(xml, ("Камера", "Camera"))
    time.sleep(1.4)
    xml = dump()
    save("land_ok_camera", xml)
    results["land_camera_labels"] = labels(xml)
    results["land_camera_root"] = root_info(xml)
    results["land_wifi"] = has_any(xml, ("Connect over Wi", "Подключить по Wi"))
    results["land_reason"] = has_any(xml, ("First connect the printer over Wi", "Сначала подключите принтер по Wi"))
    results["land_watch"] = has_any(xml, ("Watch video", "Смотреть видео"))
    results["land_expand"] = has_any(xml, ("Expand video", "Развернуть видео"))
    results["land_camera_width"] = dialog_root_width(xml, ("Camera", "Камера"))
    # orientation attempt
    if results["land_expand"] or results["land_watch"]:
        tap_any(xml, ("Развернуть видео на весь экран", "Expand video to full screen", "⛶"))
        time.sleep(1.3)
        xml = dump()
        save("land_ok_expanded", xml)
        results["land_expand_root"] = root_info(xml)
        sh("shell", "input", "keyevent", "4")
        time.sleep(0.8)
        xml = dump()
        save("land_ok_collapsed", xml)
        results["land_collapse_root"] = root_info(xml)
        results["land_fs_blocked"] = False
    else:
        results["land_fs_blocked"] = True
    tap_any(xml, ("Close", "Закрыть")) or sh("shell", "input", "keyevent", "4")

# restore
sh("shell", "settings", "put", "system", "user_rotation", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
time.sleep(0.8)
launch()
xml = dismiss_loop()
save("fu2_restored", xml)
results["restored"] = root_info(xml)
(out / "followup_h2c.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("FOLLOWUP_H2C_DONE")
print(json.dumps(results, ensure_ascii=False, indent=2))
