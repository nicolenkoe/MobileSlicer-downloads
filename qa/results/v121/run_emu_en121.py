# -*- coding: utf-8 -*-
"""Follow-up: English locale, update check, nested menus. Independent QA v0.121."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v121\emu")
log_path = out / "en_log.txt"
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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:16]}")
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

def dismiss(xml):
    labs = labels(xml)
    blob = " | ".join(labs)
    if "Got it" in labs or "GOT IT" in labs or "Viewing full screen" in blob or "ПОНЯТНО" in labs:
        if tap_any(xml, ("Got it", "GOT IT", "ПОНЯТНО", "Понятно"), pkg=None, any_pkg=True):
            time.sleep(0.7)
            return True
    if "isn't responding" in blob:
        tap_any(xml, ("Close app", "Wait"), pkg=None, any_pkg=True)
        time.sleep(1)
        return True
    return False

def dismiss_loop(n=8):
    xml = dump()
    for _ in range(n):
        if dismiss(xml):
            xml = dump()
            continue
        break
    return xml

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.5)

def ensure_app():
    xml = dismiss_loop()
    if pkg_ok(xml) and any(t in labels(xml) for t in ("Print", "Печать", "Model", "Модель", "Prepare", "Подготовка")):
        return xml
    launch()
    xml = dismiss_loop()
    return xml

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

def back():
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)

def reset_wm():
    sh("shell", "wm", "size", "reset")
    sh("shell", "wm", "density", "reset")
    sh("shell", "settings", "put", "system", "font_scale", "1.0")
    time.sleep(0.7)

def set_cover(dp_w, font, height=640):
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", f"{dp_w}x{height}")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.1)

if log_path.exists():
    log_path.unlink()

reset_wm()
# WhatsNew check on relaunch
launch()
xml = dump()
save("en00_relaunch_raw", xml)
results["whatsnew_on_relaunch"] = any("What's new" in t or "Что нового" in t or "v0.121" in t and "Camera" in joined(xml) for t in labels(xml)) or ("Что нового" in joined(xml)) or ("What's new" in joined(xml))
xml = dismiss_loop()
xml = ensure_app()
save("en01_start", xml)

# Open settings and switch to English
xml = dump()
if not tap_any(xml, ("⚙",), exact=True):
    tap_any(xml, ("App settings", "Настройки приложения"))
time.sleep(0.9)
xml = dump()
save("en02_settings_before", xml)
if not tap_any(xml, ("Язык", "Language")):
    L("LANG_ROW_MISS")
time.sleep(0.8)
xml = dump()
save("en03_language", xml)
results["language_dialog"] = labels(xml)
tap_any(xml, ("English",))
time.sleep(1.6)
xml = dismiss_loop()
xml = ensure_app()
save("en04_after_english", xml)
results["after_english"] = labels(xml)
results["switched_en"] = any(t in labels(xml) for t in ("Print", "Model", "Prepare", "Slice", "Preview"))

# Close leftover settings if still open
if any(t in labels(xml) for t in ("App settings", "Close", "Language")) and "Print" not in labels(xml) and "Model" not in labels(xml):
    tap_any(xml, ("Close", "Закрыть"))
    time.sleep(0.6)
    xml = dump()

# 5 tabs English
tab_ok = {}
for key, names in (
    ("model", ("Model",)),
    ("prep", ("Prepare",)),
    ("slice", ("Slice",)),
    ("preview", ("Preview",)),
    ("print", ("Print",)),
):
    xml = ensure_app()
    hit = nav(xml, names)
    time.sleep(1.0)
    xml = dump()
    save(f"en_tab_{key}", xml)
    tab_ok[key] = bool(hit) and pkg_ok(xml)
results["en_tabs"] = tab_ok

# English 3D fullscreen
xml = ensure_app()
nav(xml, ("Model",))
time.sleep(1.0)
xml = dump()
save("en_model2", xml)
results["en_model_labels"] = labels(xml)
fs = tap_any(xml, ("Expand 3D view to full screen", "Deploy a full-screen 3D view", "⛶"))
time.sleep(1.1)
xml = dump()
save("en_fs_sys2", xml)
xml = dismiss_loop()
xml = dump()
save("en_fs3d2", xml)
en_fs = labels(xml)
results["en_fs_labels"] = en_fs
results["en_fs_collapse"] = any("Collapse" in t for t in en_fs)
results["en_fs_swerve"] = any("Swerve" in t for t in en_fs)
results["en_fs_view"] = any("View" in t and "Preview" not in t for t in en_fs)
results["en_fs_qq"] = any("⁇" in t for t in en_fs)
results["en_fs_remove_the_view"] = any("Remove the view" in t for t in en_fs)
back()
xml = dismiss_loop()
save("en_fs_back2", xml)
results["en_fs_back"] = pkg_ok(xml) and any(t in labels(xml) for t in ("Model", "Print"))

# English camera
xml = ensure_app()
nav(xml, ("Print",))
time.sleep(1.1)
xml = dump()
save("en_print2", xml)
results["en_print_labels"] = labels(xml)
results["en_print_connect"] = ("Connect over Wi" in joined(xml)) or ("Connect via Wi" in joined(xml))
cam = tap_any(xml, ("Camera", "Printer camera"))
time.sleep(1.3)
xml = dump()
save("en_camera2", xml)
en_cam = labels(xml)
results["en_camera_labels"] = en_cam
blob = joined(xml)
results["en_camera_watch"] = ("Watch video" in blob) or ("Смотреть видео" in blob)
results["en_camera_connect"] = ("Connect over Wi" in blob) or ("Connect via Wi" in blob) or ("Connect" in blob and "Wi" in blob)
results["en_camera_close"] = "Close" in en_cam or "Закрыть" in en_cam
if results["en_camera_connect"]:
    tap_any(xml, ("Connect over Wi", "Connect via Wi", "Connect"))
    time.sleep(1.2)
    xml = dump()
    save("en_wifi2", xml)
    results["en_wifi_labels"] = labels(xml)
    results["en_find_on_network"] = any("Find on network" in t or "Find" in t for t in labels(xml))
    tap_any(xml, ("CANCEL", "Cancel", "Close")) or back()
    time.sleep(0.5)
else:
    tap_any(xml, ("Close",)) or back()

# Nested English
xml = ensure_app()
nav(xml, ("Print",))
time.sleep(0.8)
xml = dump()
if tap_any(xml, ("Printer list", "Bambu Lab H2C", "H2C")):
    time.sleep(1.0)
    xml = dump()
    save("en_printers2", xml)
    results["en_printers_labels"] = labels(xml)
    back()
    time.sleep(0.5)

xml = ensure_app()
nav(xml, ("Prepare",))
time.sleep(1.0)
xml = dump()
save("en_prepare2", xml)
results["en_prepare_labels"] = labels(xml)
if tap_any(xml, ("AMS",)):
    time.sleep(1.0)
    xml = dump()
    save("en_ams2", xml)
    results["en_ams_labels"] = labels(xml)
    back()
    time.sleep(0.5)

xml = ensure_app()
nav(xml, ("Model",))
time.sleep(0.8)
xml = dump()
if tap_any(xml, ("More", "Ещё")):
    time.sleep(0.8)
    xml = dump()
    save("en_model_more", xml)
    results["en_model_more"] = labels(xml)
    back()

# Update check
xml = ensure_app()
nav(xml, ("Print",))
time.sleep(0.8)
xml = dump()
save("en_before_update", xml)
upd = tap_any(xml, ("v0.121", "Check for updates", "Version 0.121"))
time.sleep(6.0)
xml = dump()
save("en_update", xml)
results["update_tapped"] = bool(upd)
results["update_labels"] = labels(xml)
ublob = joined(xml)
results["update_no_download"] = any(s in ublob for s in (
    "Nothing downloaded", "Ничего не скачано", "Update not required",
    "Обновление не требуется", "latest", "самая свежая", "up to date", "No update",
))
results["update_offers_download"] = ("Download" in ublob or "Скачать" in ublob) and ("0.119" in ublob or "0.120" in ublob)
tap_any(xml, ("OK", "ОК", "Close", "Later")) or back()
time.sleep(0.5)

# English cover 320 font 1.3
set_cover(320, 1.3)
launch()
xml = dismiss_loop()
xml = ensure_app()
save("en_c320_f13_start", xml)
nav(xml, ("Print", "Печать"))
time.sleep(1.0)
xml = dump()
save("en_c320_f13_print", xml)
results["en_c320_print"] = labels(xml)
if tap_any(xml, ("Camera", "Камера")):
    time.sleep(1.2)
    xml = dump()
    save("en_c320_f13_camera", xml)
    results["en_c320_camera"] = labels(xml)
    results["en_c320_watch"] = "Watch video" in joined(xml)
    results["en_c320_connect"] = ("Connect" in joined(xml) and "Wi" in joined(xml))
    tap_any(xml, ("Close", "Закрыть")) or back()

# English cover 280 font 1.3
set_cover(280, 1.3)
launch()
xml = dismiss_loop()
xml = ensure_app()
nav(xml, ("Print", "Печать"))
time.sleep(1.0)
xml = dump()
save("en_c280_f13_print", xml)
if tap_any(xml, ("Camera", "Камера")):
    time.sleep(1.2)
    xml = dump()
    save("en_c280_f13_camera", xml)
    results["en_c280_camera"] = labels(xml)
    tap_any(xml, ("Close", "Закрыть")) or back()

reset_wm()
launch()
xml = dismiss_loop()
save("en99_restored", xml)

crash = sh("logcat", "-d", "-t", "120", "AndroidRuntime:E", "*:S")
(out / "en_crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
(out / "en_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("EN121_DONE")
print("OK")
