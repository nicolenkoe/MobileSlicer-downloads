# -*- coding: utf-8 -*-
"""Follow-up emulator QA after immersive overlay interrupted first smoke."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v120\emu")
out.mkdir(parents=True, exist_ok=True)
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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:8]}")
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
    L(f"TAP {needle} -> {(n['text'] or n['desc'])[:70]} @{x},{y}")
    return True

def tap_any(xml, needles, **kw):
    for needle in needles:
        if tap_match(xml, needle, **kw):
            return needle
    return None

def joined(xml):
    return " | ".join(labels(xml))

def dismiss_overlays(xml=None, rounds=8):
    if xml is None:
        xml = dump()
    for _ in range(rounds):
        labs = labels(xml)
        j = " | ".join(labs)
        acted = False
        if "Viewing full screen" in j or "Got it" in labs or "GOT IT" in labs or "ПОНЯТНО" in labs:
            if tap_any(xml, ("Got it", "GOT IT", "ПОНЯТНО", "Понятно"), any_pkg=True, pkg=None):
                time.sleep(0.7)
                xml = dump()
                acted = True
        if "isn't responding" in j or "не отвечает" in j:
            tap_any(xml, ("Wait", "Close app", "Подождать", "Закрыть"), any_pkg=True, pkg=None)
            time.sleep(1.0)
            xml = dump()
            acted = True
        if not acted:
            break
    return xml

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "input", "keyevent", "KEYCODE_HOME")
    time.sleep(0.3)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.2)

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

def reset_wm():
    sh("shell", "wm", "size", "reset")
    sh("shell", "wm", "density", "reset")
    sh("shell", "settings", "put", "system", "font_scale", "1.0")

def set_cover(dp_w, font, height=640):
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", f"{dp_w}x{height}")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.1)

if log_path.exists():
    log_path.unlink()

reset_wm()
xml = dump()
xml = dismiss_overlays(xml)
save("f00_current", xml)
if not pkg_ok(xml) or not any(t in labels(xml) for t in ("Print", "Печать", "Model", "Модель")):
    launch()
    xml = dismiss_overlays()
    save("f01_relaunch", xml)

# Switch UI language to Russian for claimed copy
xml = dump()
if tap_any(xml, ("App settings", "⚙")):
    time.sleep(0.9)
    xml = dump()
    save("f02_settings", xml)
    results["settings_labels"] = labels(xml)
    if tap_any(xml, ("Language", "Язык")):
        time.sleep(0.8)
        xml = dump()
        save("f03_language", xml)
        tap_any(xml, ("Русский", "Russian"))
        time.sleep(1.4)
        xml = dismiss_overlays()
        save("f04_after_ru", xml)
        results["switched_ru"] = any(t in labels(xml) for t in ("Печать", "Модель", "Камера"))
    else:
        sh("shell", "input", "keyevent", "4")
        time.sleep(0.4)
else:
    results["switched_ru"] = False

# Theme dialog if reachable
xml = dump()
if tap_any(xml, ("App settings", "Настройки приложения", "⚙")):
    time.sleep(0.8)
    xml = dump()
    save("f05_settings2", xml)
    if tap_any(xml, ("Тема", "Theme")):
        time.sleep(0.8)
        xml = dump()
        save("f06_theme", xml)
        results["theme_labels"] = labels(xml)
        tap_any(xml, ("Отмена", "Cancel", "Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
        time.sleep(0.5)
    tap_any(dump(), ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.4)

# 3D fullscreen again, dismiss immersive, then Back
xml = dump()
nav(xml, ("Модель", "Model"))
time.sleep(1.0)
xml = dump()
save("f07_model", xml)
fs = tap_any(xml, ("Deploy a full-screen 3D view", "Развернуть 3D-просмотр на весь экран", "⛶"))
time.sleep(1.0)
xml = dump()
xml = dismiss_overlays(xml)
save("f08_fs3d", xml)
results["fs3d_labels"] = labels(xml)
results["fs3d_open"] = pkg_ok(xml) and (
    any("Свернуть" in t or "Collapse" in t or "Close full" in t or "Закрыть полноэкран" in t or t.startswith("⛶") for t in labels(xml))
    or "The model is not loaded" in joined(xml)
    or "Модель не загружена" in joined(xml)
)
sh("shell", "input", "keyevent", "4")
time.sleep(0.9)
xml = dump()
xml = dismiss_overlays(xml)
save("f09_fs3d_back", xml)
results["fs3d_back"] = pkg_ok(xml) and any(t in labels(xml) for t in ("Prepare", "Подготовка", "Model", "Модель", "Print", "Печать"))

# Camera gate RU/current
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(1.1)
xml = dump()
save("f10_print", xml)
results["print_labels"] = labels(xml)
cam = tap_any(xml, ("Камера", "Camera"))
time.sleep(1.3)
xml = dump()
save("f11_camera", xml)
cj = joined(xml)
results["camera_labels"] = labels(xml)
results["camera_opened"] = bool(cam) and (("Камера" in cj) or ("Camera" in cj))
results["watch_video_present"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
results["wifi_action"] = ("Подключить по Wi" in cj) or ("Connect over Wi" in cj) or ("Connect via Wi" in cj)
results["wifi_reason"] = ("Сначала подключите" in cj) or ("Connect the printer" in cj) or ("Wi‑Fi" in cj) or ("Wi-Fi" in cj)
results["camera_close"] = ("Закрыть" in cj) or ("Close" in cj)
# Problem→Action: tap connect
if results["wifi_action"]:
    tap_any(xml, ("Подключить по Wi", "Connect over Wi", "Connect via Wi"))
    time.sleep(1.3)
    xml = dump()
    save("f12_wifi_from_camera", xml)
    wj = joined(xml)
    results["wifi_from_camera_labels"] = labels(xml)
    results["wifi_dialog_opened"] = any(k in wj for k in ("Найти", "Find", "Адрес", "Address", "Серийный", "Serial", "Connect", "Подключ", "код", "code"))
    # do not enter secrets; close
    tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)
else:
    tap_any(xml, ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# Files gate
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.8)
xml = dump()
files = tap_any(xml, ("Файлы", "Files"))
time.sleep(1.2)
xml = dump()
save("f13_files", xml)
fj = joined(xml)
results["files_opened"] = bool(files)
results["files_labels"] = labels(xml)
results["files_action"] = ("Подключить" in fj) or ("Connect" in fj) or ("Wi" in fj) or ("сначала" in fj.lower())
tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel", "OK", "ОК")) or sh("shell", "input", "keyevent", "4")
time.sleep(0.6)

# Update check
xml = dump()
ver = tap_any(xml, ("v0.120", "Version 0.120", "0.120"))
time.sleep(4.0)
xml = dump()
save("f14_update", xml)
uj = joined(xml)
results["update_tapped"] = bool(ver)
results["update_labels"] = labels(xml)
results["update_not_required"] = any(k in uj.lower() for k in ("не требуется", "not required", "самая свежая", "latest version", "nothing downloaded", "ничего не скачано", "up to date"))
results["update_offered_old"] = (("скачать" in uj.lower()) or ("download" in uj.lower())) and (("0.119" in uj) or ("0.118" in uj))
tap_any(xml, ("ОК", "OK", "Позже", "Later", "Отмена", "Cancel"))
time.sleep(0.5)

# Import two cubes for select-all if possible
xml = dump()
nav(xml, ("Модель", "Model"))
time.sleep(0.8)
xml = dump()
# push fixtures
fix = r"C:\Users\Админ\Documents\MobileSlicer\qa\fixtures\stl\cube20.stl"
sh("push", fix, "/sdcard/Download/cube20.stl")
opened = tap_any(xml, ("＋", "Open model", "Открыть"))
time.sleep(1.2)
xml = dump()
save("f15_picker", xml)
results["picker_labels"] = labels(xml)[:30]
# try downloads / cube
picked = tap_any(xml, ("cube20", "Download", "Загрузки", "Files", "Файлы"), any_pkg=True, pkg=None)
time.sleep(1.0)
xml = dump()
if not picked or "cube20" not in joined(xml):
    tap_any(xml, ("Download", "Загрузки", "Documents", "Документы"), any_pkg=True, pkg=None)
    time.sleep(0.8)
    xml = dump()
    save("f16_picker_dl", xml)
    tap_any(xml, ("cube20",), any_pkg=True, pkg=None)
    time.sleep(1.5)
xml = dump()
xml = dismiss_overlays(xml)
save("f17_after_import", xml)
results["imported"] = ("cube20" in joined(xml).lower()) or ("20" in joined(xml) and "mm" in joined(xml).lower()) or ("Модель не загружена" not in joined(xml) and "model is not loaded" not in joined(xml).lower() and pkg_ok(xml))
# copies then select all
if results["imported"]:
    tap_any(xml, ("Copies", "Копии"))
    time.sleep(0.8)
    xml = dump()
    save("f18_copies", xml)
    tap_any(xml, ("＋", "+", "Copy", "Копия", "Добавить"))
    time.sleep(0.8)
    xml = dump()
    save("f19_copied", xml)
    # object picker
    if tap_any(xml, ("Выбрать объекты", "Select objects", "объект", "Object")):
        time.sleep(0.7)
        xml = dump()
        save("f20_select", xml)
        results["select_labels"] = labels(xml)
        results["select_all_visible"] = ("Все" in labels(xml)) or ("All" in labels(xml))
        if results["select_all_visible"]:
            tap_any(xml, ("Все", "All"))
            time.sleep(0.6)
            xml = dump()
            save("f21_all", xml)
            results["select_all_applied"] = True
        else:
            tap_any(xml, ("Отмена", "Cancel", "Готово", "Done"))
    else:
        # More menu
        tap_any(xml, ("More", "Ещё", "⋯", "..."))
        time.sleep(0.7)
        xml = dump()
        save("f20_more", xml)
        results["more_labels"] = labels(xml)
        results["select_all_visible"] = ("Все" in joined(xml)) or ("Select objects" in joined(xml)) or ("Выбрать объекты" in joined(xml))
        if tap_any(xml, ("Выбрать объекты", "Select objects")):
            time.sleep(0.6)
            xml = dump()
            save("f21_select", xml)
            results["select_labels"] = labels(xml)
            results["select_all_visible"] = ("Все" in labels(xml)) or ("All" in labels(xml))
            tap_any(xml, ("Все", "All", "Отмена", "Cancel"))
            time.sleep(0.4)
else:
    results["select_all_visible"] = False
    sh("shell", "input", "keyevent", "4")
    time.sleep(0.4)

# Cover matrix 280/320 x 1.0/1.3 — camera + print + nav
cover = []
for w in (280, 320):
    for font in (1.0, 1.3):
        tag = f"c{w}_f{str(font).replace('.', '')}"
        L("COVER " + tag)
        set_cover(w, font)
        launch()
        xml = dismiss_overlays()
        save(f"{tag}_start", xml)
        rec = {"tag": tag, "w": w, "font": font, "start_ok": pkg_ok(xml), "labels": labels(xml)[:20]}
        tabs_hit = []
        for names in (("Модель", "Model"), ("Подготовка", "Prepare", "Prep."), ("Нарезка", "Slice"), ("Просмотр", "Preview"), ("Печать", "Print")):
            xml = dump()
            xml = dismiss_overlays(xml)
            hit = nav(xml, names)
            time.sleep(0.9)
            xml = dump()
            if hit:
                tabs_hit.append(names[0])
        rec["tabs"] = tabs_hit
        xml = dump()
        nav(xml, ("Печать", "Print"))
        time.sleep(1.0)
        xml = dump()
        save(f"{tag}_print", xml)
        rec["print_labels"] = labels(xml)
        rec["camera_btn"] = any(t in labels(xml) for t in ("Камера", "Camera"))
        rec["nav_print"] = any(t in labels(xml) for t in ("Печать", "Print"))
        rec["connect"] = any("Wi" in t for t in labels(xml))
        if rec["camera_btn"]:
            tap_any(xml, ("Камера", "Camera"))
            time.sleep(1.2)
            xml = dump()
            save(f"{tag}_camera", xml)
            cj = joined(xml)
            rec["camera_labels"] = labels(xml)
            rec["watch"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
            rec["wifi"] = ("Подключить по Wi" in cj) or ("Connect over Wi" in cj) or ("Connect" in cj and "Wi" in cj)
            rec["close"] = ("Закрыть" in cj) or ("Close" in cj)
            tap_any(xml, ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
            time.sleep(0.5)
        # clipping heuristic: printer name / camera / nav present
        rec["clip_nav"] = not rec["nav_print"]
        cover.append(rec)
        L("COVER_REC " + json.dumps({k: rec[k] for k in rec if k not in ("labels", "print_labels", "camera_labels")}, ensure_ascii=False))

reset_wm()
launch()
xml = dismiss_overlays()
save("f99_restored", xml)

crash = sh("logcat", "-d", "-t", "120", "AndroidRuntime:E", "*:S")
(out / "followup_crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
results["cover"] = cover
(out / "followup_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("FOLLOWUP_DONE")
print("OK")
