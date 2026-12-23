# -*- coding: utf-8 -*-
"""Independent emulator QA for MobileSlicer v0.121. Not a physical Fold test."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v121\emu")
out.mkdir(parents=True, exist_ok=True)
log_path = out / "run_log.txt"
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

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]

def descs(xml):
    return [m.group(1) for m in re.finditer(r'content-desc="([^"]*)"', xml) if m.group(1)]

def labels(xml):
    return texts(xml) + descs(xml)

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
            "cls": attr("class"), "click": attr("clickable"),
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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:14]}")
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

def dismiss(xml=None):
    if xml is None:
        xml = dump()
    labs = labels(xml)
    blob = " | ".join(labs)
    # System immersive sheet after 3D fullscreen
    if "Got it" in labs or "GOT IT" in labs or "Viewing full screen" in blob:
        if tap_any(xml, ("Got it", "GOT IT"), pkg=None, any_pkg=True):
            time.sleep(0.7)
            return True
    for lab in ("ПОНЯТНО", "Понятно", "GOT IT", "Got it", "Close app", "Wait"):
        if any(lab.lower() == t.lower() for t in labs):
            if tap_match(xml, lab, pkg=None, any_pkg=True, exact=True) or tap_match(xml, lab, pkg=None, any_pkg=True):
                time.sleep(0.8)
                return True
    if "isn't responding" in blob or "не отвечает" in blob:
        tap_any(xml, ("Close app", "Закрыть приложение", "Wait", "Подождать"), pkg=None, any_pkg=True)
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
    sh("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(0.3)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.4)

def ensure_app():
    xml = dismiss_loop()
    for _ in range(8):
        if pkg_ok(xml) and any(t in labels(xml) for t in ("Печать", "Print", "Модель", "Model")):
            return xml
        if tap_any(xml, ("Bambu", "Далее", "Готово", "Выбрать", "Select", "Continue", "Продолжить")):
            time.sleep(1.0)
            xml = dismiss_loop()
            continue
        break
    return xml

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

def reset_wm():
    sh("shell", "wm", "size", "reset")
    sh("shell", "wm", "density", "reset")
    sh("shell", "settings", "put", "system", "font_scale", "1.0")
    time.sleep(0.6)

def set_cover(dp_w, font, height=640):
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", f"{dp_w}x{height}")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.1)

def set_fold(font=1.3):
    # ~600x900 dp at density 160
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", "600x900")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.1)

def back():
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)

def watch_absent(xml):
    blob = joined(xml)
    return ("Смотреть видео" not in blob) and ("Watch video" not in blob)

def wifi_action(xml):
    blob = joined(xml)
    return ("Подключить по Wi" in blob) or ("Connect over Wi" in blob) or ("Connect via Wi" in blob)

# ---------- start ----------
if log_path.exists():
    log_path.unlink()
reset_wm()
sh("logcat", "-c")
results["wm_default"] = sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip()
results["font_default"] = sh("shell", "settings", "get", "system", "font_scale").strip()
results["locale"] = sh("shell", "getprop", "persist.sys.locale").strip()

launch()
xml = dump()
save("00_launch", xml)
xml = dismiss_loop()
xml = ensure_app()
save("01_after_dismiss", xml)
results["whatsnew"] = labels(xml)[:40]
results["pkg_after_start"] = pkg_ok(xml)

# 5 tabs
tabs = [
    ("model", ("Модель", "Model")),
    ("prep", ("Подготовка", "Prepare", "Prep.", "Prep")),
    ("slice", ("Нарезка", "Slice")),
    ("preview", ("Просмотр", "Preview")),
    ("print", ("Печать", "Print")),
]
tab_ok = {}
for key, names in tabs:
    xml = dump()
    xml = dismiss_loop()
    hit = nav(xml, names)
    time.sleep(1.1)
    xml = dump()
    save(f"tab_{key}", xml)
    tab_ok[key] = bool(hit) and pkg_ok(xml) and len(labels(xml)) >= 4
    L(f"TAB {key} hit={hit} ok={tab_ok[key]}")
results["tabs"] = tab_ok

# 3D fullscreen current language
xml = dump()
nav(xml, ("Модель", "Model"))
time.sleep(1.0)
xml = dump()
save("model_before_fs", xml)
fs = tap_any(xml, (
    "Развернуть 3D-просмотр на весь экран",
    "Expand 3D view to full screen",
    "Deploy a full-screen 3D view",
    "⛶",
))
time.sleep(1.1)
xml = dump()
save("model_fullscreen_sys", xml)
if dismiss(xml) or "Got it" in labels(xml) or "Viewing full screen" in joined(xml):
    xml = dismiss_loop()
xml = dump()
save("model_fullscreen", xml)
fs_labels = labels(xml)
results["fs3d_open"] = bool(fs) and pkg_ok(xml)
results["fs3d_labels"] = fs_labels
results["fs3d_has_collapse"] = any("Свернуть" in t or t.endswith("Collapse") or "Collapse" in t for t in fs_labels)
results["fs3d_has_swerve"] = any("Swerve" in t for t in fs_labels)
results["fs3d_has_view"] = any(t.strip() in ("↺ Вид", "↺ View", "View") or t.endswith("View") or "↺ View" in t or "↺ Вид" in t for t in fs_labels)
results["fs3d_has_qq_view"] = any("⁇" in t and "View" in t for t in fs_labels)
back()
xml = dismiss_loop()
save("model_after_fs_back", xml)
results["fs3d_back"] = pkg_ok(xml) and any(t in labels(xml) for t in ("Модель", "Model", "Печать", "Print"))

# Camera without Wi-Fi
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(1.1)
xml = dump()
save("print_before_camera", xml)
results["print_labels"] = labels(xml)
results["print_status_action"] = wifi_action(xml)
cam = tap_any(xml, ("Камера", "Camera", "Printer camera", "▣"))
time.sleep(1.3)
xml = dump()
save("camera_gate", xml)
results["camera_opened"] = bool(cam) and pkg_ok(xml)
results["camera_labels"] = labels(xml)
results["camera_watch_absent"] = watch_absent(xml)
results["camera_wifi_action"] = wifi_action(xml)
results["camera_close"] = any(t in labels(xml) for t in ("Закрыть", "Close"))
results["camera_crash_free"] = pkg_ok(xml)
if results["camera_wifi_action"]:
    tap_any(xml, ("Подключить по Wi", "Connect over Wi", "Connect via Wi", "Connect"))
    time.sleep(1.2)
    xml = dump()
    save("wifi_dialog", xml)
    results["wifi_dialog_labels"] = labels(xml)
    results["wifi_find"] = any("Найти" in t or "Find on network" in t or "Find" in t for t in labels(xml))
    tap_any(xml, ("ОТМЕНА", "Отмена", "CANCEL", "Cancel", "Закрыть", "Close")) or back()
    time.sleep(0.6)
else:
    tap_any(xml, ("Закрыть", "Close")) or back()
    time.sleep(0.5)

# Files Problem→Action
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.9)
xml = dump()
if tap_any(xml, ("Файлы", "Files", "Printer files")):
    time.sleep(1.2)
    xml = dump()
    save("files_gate", xml)
    results["files_labels"] = labels(xml)
    results["files_wifi_or_dialog"] = wifi_action(xml) or any("Подключение" in t or "Connect" in t or "Wi" in t for t in labels(xml))
    tap_any(xml, ("ОТМЕНА", "Отмена", "CANCEL", "Cancel", "Закрыть", "Close")) or back()
    time.sleep(0.5)

# Nested: settings / language / theme / printer list / AMS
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
    if tap_any(xml, ("Language", "Язык")):
        time.sleep(0.8)
        xml = dump()
        save("language", xml)
        results["language_labels"] = labels(xml)
        tap_any(xml, ("English",))
        time.sleep(1.5)
        xml = dismiss_loop()
        save("after_english", xml)
        results["switched_en"] = any(t in labels(xml) for t in ("Print", "Model", "Prepare"))
    else:
        tap_any(xml, ("Close", "Закрыть")) or back()

# If still not English, try settings again
xml = dump()
if not any(t == "Print" or t == "Model" for t in labels(xml)):
    if tap_any(xml, ("App settings", "Настройки приложения", "⚙")):
        time.sleep(0.8)
        xml = dump()
        if tap_any(xml, ("Language", "Язык")):
            time.sleep(0.7)
            xml = dump()
            tap_any(xml, ("English",))
            time.sleep(1.4)
            xml = dismiss_loop()
            save("after_english_retry", xml)

# English 3D fullscreen
xml = dump()
nav(xml, ("Model", "Модель"))
time.sleep(1.0)
xml = dump()
save("en_model", xml)
results["en_model_labels"] = labels(xml)
fs = tap_any(xml, (
    "Expand 3D view to full screen",
    "Deploy a full-screen 3D view",
    "Развернуть 3D-просмотр на весь экран",
    "⛶",
))
time.sleep(1.1)
xml = dump()
save("en_fs_sys", xml)
xml = dismiss_loop()
xml = dump()
save("en_fs3d", xml)
en_fs = labels(xml)
results["en_fs_labels"] = en_fs
results["en_fs_collapse"] = any("Collapse" in t for t in en_fs)
results["en_fs_swerve"] = any("Swerve" in t for t in en_fs)
results["en_fs_view"] = any(("↺ View" in t) or t.strip() == "View" or t.strip() == "↺ View" for t in en_fs)
results["en_fs_qq_view"] = any("⁇" in t for t in en_fs)
results["en_fs_remove_the_view"] = any("Remove the view" in t for t in en_fs)
back()
xml = dismiss_loop()
save("en_fs_back", xml)
results["en_fs_back"] = pkg_ok(xml)

# English camera gate
xml = dump()
nav(xml, ("Print", "Печать"))
time.sleep(1.1)
xml = dump()
save("en_print", xml)
results["en_print_labels"] = labels(xml)
results["en_print_connect"] = wifi_action(xml)
cam = tap_any(xml, ("Camera", "Камера", "Printer camera"))
time.sleep(1.3)
xml = dump()
save("en_camera", xml)
en_cam = labels(xml)
results["en_camera_labels"] = en_cam
results["en_camera_watch_absent"] = watch_absent(xml)
results["en_camera_connect"] = wifi_action(xml)
results["en_camera_close"] = any(t in ("Close", "Закрыть") or t.endswith("Close") for t in en_cam)
results["en_camera_expand_live"] = any("Expand video" in t for t in en_cam)
results["en_camera_collapse_live"] = any("Collapse video" in t for t in en_cam)
if results["en_camera_connect"]:
    tap_any(xml, ("Connect over Wi", "Connect via Wi", "Connect", "Подключить по Wi"))
    time.sleep(1.2)
    xml = dump()
    save("en_wifi", xml)
    results["en_wifi_labels"] = labels(xml)
    results["en_find_on_network"] = any("Find on network" in t or "Find" in t for t in labels(xml))
    tap_any(xml, ("CANCEL", "Cancel", "Close", "ОТМЕНА")) or back()
    time.sleep(0.5)
else:
    tap_any(xml, ("Close", "Закрыть")) or back()

# Nested English: printer list, AMS, prepare printer chooser
xml = dump()
nav(xml, ("Print", "Печать"))
time.sleep(0.8)
xml = dump()
if tap_any(xml, ("Printer list", "Список принтеров", "Bambu Lab H2C", "H2C")):
    time.sleep(1.0)
    xml = dump()
    save("en_printers", xml)
    results["en_printers_labels"] = labels(xml)
    back()
    time.sleep(0.5)

xml = dump()
nav(xml, ("Prepare", "Подготовка"))
time.sleep(1.0)
xml = dump()
save("en_prepare", xml)
results["en_prepare_labels"] = labels(xml)
if tap_any(xml, ("AMS", "spools")):
    time.sleep(1.0)
    xml = dump()
    save("en_ams", xml)
    results["en_ams_labels"] = labels(xml)
    back()
    time.sleep(0.5)
xml = dump()
if tap_any(xml, ("Printer", "Bambu Lab H2C")):
    time.sleep(0.9)
    xml = dump()
    save("en_printer_chooser", xml)
    results["en_printer_chooser_labels"] = labels(xml)
    back()

# Update check: must not download older/equal
xml = dump()
nav(xml, ("Print", "Печать", "Model", "Модель"))
time.sleep(0.7)
xml = dump()
upd = tap_any(xml, ("v0.121", "Check for updates", "Version 0.121"))
if not upd:
    # version chip often top-right
    tap_any(xml, ("v0.121",))
time.sleep(4.5)
xml = dump()
save("update_check", xml)
results["update_labels"] = labels(xml)
ublob = joined(xml)
results["update_no_download"] = (
    ("Nothing downloaded" in ublob)
    or ("Ничего не скачано" in ublob)
    or ("Update not required" in ublob)
    or ("Обновление не требуется" in ublob)
    or ("latest" in ublob.lower())
    or ("самая свежая" in ublob)
)
results["update_offers_old"] = ("0.119" in ublob and "Download" in ublob) or ("0.120" in ublob and "Download" in ublob)
tap_any(xml, ("OK", "ОК", "Close", "Закрыть", "Later", "Позже")) or back()
time.sleep(0.5)

# Cover matrix 280/320 x 1.0/1.3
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
        rec = {"tag": tag, "w": w, "font": font, "start_ok": pkg_ok(xml), "wm": sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip()}
        tabs_hit = []
        for names in (("Model", "Модель"), ("Prepare", "Подготовка", "Prep."), ("Slice", "Нарезка"), ("Preview", "Просмотр"), ("Print", "Печать")):
            xml = dump()
            xml = dismiss_loop()
            hit = nav(xml, names)
            time.sleep(0.9)
            xml = dump()
            if hit:
                tabs_hit.append(names[0])
        rec["tabs"] = tabs_hit
        xml = dump()
        nav(xml, ("Print", "Печать"))
        time.sleep(1.0)
        xml = dump()
        save(f"{tag}_print", xml)
        rec["print_labels"] = labels(xml)
        rec["camera_btn"] = any(t in labels(xml) for t in ("Camera", "Камера"))
        rec["nav_print"] = any(t in labels(xml) for t in ("Print", "Печать"))
        rec["connect"] = wifi_action(xml)
        if rec["camera_btn"]:
            tap_any(xml, ("Camera", "Камера"))
            time.sleep(1.2)
            xml = dump()
            save(f"{tag}_camera", xml)
            rec["camera_labels"] = labels(xml)
            rec["watch"] = not watch_absent(xml)
            rec["wifi"] = wifi_action(xml)
            rec["close"] = any(t in labels(xml) for t in ("Close", "Закрыть"))
            tap_any(xml, ("Close", "Закрыть")) or back()
            time.sleep(0.5)
        rec["clip_nav"] = not rec["nav_print"]
        cover.append(rec)
        L("COVER_REC " + json.dumps({k: rec[k] for k in rec if k not in ("print_labels", "camera_labels")}, ensure_ascii=False))
results["cover"] = cover

# Fold ~600 dp font 1.3 camera gate
set_fold(1.3)
launch()
xml = dismiss_loop()
xml = ensure_app()
save("fold600_start", xml)
nav(xml, ("Print", "Печать"))
time.sleep(1.0)
xml = dump()
save("fold600_print", xml)
results["fold600_print"] = labels(xml)
if tap_any(xml, ("Camera", "Камера")):
    time.sleep(1.2)
    xml = dump()
    save("fold600_camera", xml)
    results["fold600_camera"] = labels(xml)
    results["fold600_watch_absent"] = watch_absent(xml)
    results["fold600_wifi"] = wifi_action(xml)
    tap_any(xml, ("Close", "Закрыть")) or back()

reset_wm()
launch()
xml = dismiss_loop()
save("99_restored", xml)

crash = sh("logcat", "-d", "-t", "200", "AndroidRuntime:E", "*:S")
(out / "crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
(out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("QA121_DONE")
print("OK")
