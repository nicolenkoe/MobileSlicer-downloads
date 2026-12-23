# -*- coding: utf-8 -*-
"""Remaining default-size emulator checks for v0.120."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v120\emu")
log_path = out / "remain_log.txt"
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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)} sample={labels(xml)[:10]}")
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
    for _ in range(6):
        labs = labels(xml)
        j = " | ".join(labs)
        if any(x in labs for x in ("Got it", "GOT IT", "ПОНЯТНО")) or "Viewing full screen" in j:
            tap_any(xml, ("Got it", "GOT IT", "ПОНЯТНО"), any_pkg=True, pkg=None)
            time.sleep(0.6)
            xml = dump()
            continue
        if "isn't responding" in j:
            tap_any(xml, ("Wait", "Close app"), any_pkg=True, pkg=None)
            time.sleep(1)
            xml = dump()
            continue
        break
    return xml

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.3)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.2)

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

if log_path.exists():
    log_path.unlink()

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("logcat", "-c")
launch()
xml = dismiss()
save("r00_start", xml)
results["wm"] = sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip()

# 3D fullscreen
nav(xml, ("Модель", "Model"))
time.sleep(0.9)
xml = dump()
save("r01_model", xml)
fs = tap_any(xml, ("Развернуть 3D-просмотр на весь экран", "Deploy a full-screen 3D view", "⛶"))
time.sleep(1.0)
xml = dump()
xml = dismiss(xml)
save("r02_fs3d", xml)
results["fs3d_open_labels"] = labels(xml)
results["fs3d_opened"] = pkg_ok(xml) and (
    any("полноэкран" in t.lower() or "full screen" in t.lower() or "Свернуть" in t or t.startswith("⁇") or "View" in t for t in labels(xml))
    or "не загружена" in joined(xml).lower()
    or "not loaded" in joined(xml).lower()
)
# collapse with Back
sh("shell", "input", "keyevent", "4")
time.sleep(0.9)
xml = dump()
xml = dismiss(xml)
save("r03_fs3d_back", xml)
results["fs3d_back_ok"] = pkg_ok(xml) and any(t in labels(xml) for t in ("Подготовка", "Prepare", "Модель", "Model"))
results["fs3d_back_labels"] = labels(xml)[:20]

# Camera default size
nav(xml, ("Печать", "Print"))
time.sleep(1.0)
xml = dump()
save("r04_print", xml)
results["print_labels"] = labels(xml)
cam = tap_any(xml, ("Камера", "Camera"))
time.sleep(1.2)
xml = dump()
save("r05_camera", xml)
cj = joined(xml)
results["camera_labels"] = labels(xml)
results["camera_opened"] = bool(cam) and (("Камера" in cj) or ("Camera" in cj))
results["watch_video"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
results["wifi_btn"] = ("Подключить по Wi" in cj) or ("Connect over Wi" in cj)
results["reason"] = ("Сначала подключите" in cj) or ("Connect" in cj)
# Problem -> Action
if results["wifi_btn"]:
    tap_any(xml, ("Подключить по Wi", "Connect over Wi"))
    time.sleep(1.3)
    xml = dump()
    save("r06_wifi", xml)
    wj = joined(xml)
    results["wifi_labels"] = labels(xml)
    results["wifi_opened"] = any(k in wj for k in ("Найти по Wi", "Find", "Адрес", "Address", "Серийный", "Serial", "код", "code", "Подключение"))
    # close wifi dialog without connecting
    if not tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel")):
        sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)
    xml = dump()
    save("r07_after_wifi_close", xml)
else:
    tap_any(xml, ("Закрыть", "Close"))
    time.sleep(0.5)

# Files gate
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.8)
xml = dump()
files = tap_any(xml, ("Файлы", "Files"))
time.sleep(1.2)
xml = dump()
save("r08_files", xml)
fj = joined(xml)
results["files_opened"] = bool(files)
results["files_labels"] = labels(xml)
results["files_action"] = ("Подключить" in fj) or ("Connect" in fj) or ("Wi" in fj) or ("сначала" in fj.lower()) or ("Close" in fj) or ("Закрыть" in fj)
if not tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel", "OK", "ОК", "Подключить по Wi")):
    sh("shell", "input", "keyevent", "4")
time.sleep(0.6)
# if wifi opened from files, close it
xml = dump()
if "Найти по Wi" in joined(xml) or "Адрес в Wi" in joined(xml):
    tap_any(xml, ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.5)

# Update
xml = dump()
if not pkg_ok(xml):
    launch(); xml = dismiss()
ver = tap_any(xml, ("v0.120", "Версия 0.120", "Version 0.120"))
time.sleep(4.5)
xml = dump()
save("r09_update", xml)
uj = joined(xml)
results["update_tapped"] = bool(ver)
results["update_labels"] = labels(xml)
results["update_not_required"] = any(k in uj.lower() for k in (
    "не требуется", "not required", "самая свежая", "latest", "ничего не скачано", "nothing downloaded", "up to date", "no update"
))
results["update_download_offered"] = (("Скачать" in uj) or ("Download" in uj) or ("Доступна версия" in uj) or ("Update available" in uj))
tap_any(xml, ("ОК", "OK", "Позже", "Later"))
time.sleep(0.5)

# Import + select all
xml = dump()
nav(xml, ("Модель", "Model"))
time.sleep(0.8)
xml = dump()
sh("push", r"C:\Users\Админ\Documents\MobileSlicer\qa\fixtures\stl\cube20.stl", "/sdcard/Download/cube20.stl")
sh("push", r"C:\Users\Админ\Documents\MobileSlicer\qa\fixtures\stl\cube40.stl", "/sdcard/Download/cube40.stl")
opened = tap_any(xml, ("＋",))
time.sleep(1.4)
xml = dump()
save("r10_picker", xml)
results["picker_labels"] = labels(xml)[:40]
# Documents picker navigation
for lab in ("Download", "Загрузки", "Downloads", "Показать корни", "Show roots", "Files", "Файлы"):
    if lab.lower() in joined(xml).lower() or any(lab.lower() in t.lower() for t in labels(xml)):
        tap_any(xml, (lab,), any_pkg=True, pkg=None)
        time.sleep(0.8)
        xml = dump()
        break
# hamburger / roots
if "cube20" not in joined(xml).lower():
    # try open drawer
    sh("shell", "input", "tap", "80", "180")
    time.sleep(0.7)
    xml = dump()
    save("r11_picker_drawer", xml)
    tap_any(xml, ("Download", "Загрузки", "Downloads"), any_pkg=True, pkg=None)
    time.sleep(0.9)
    xml = dump()
save("r12_picker_list", xml)
picked = tap_any(xml, ("cube20.stl", "cube20"), any_pkg=True, pkg=None)
time.sleep(2.0)
xml = dump()
xml = dismiss(xml)
save("r13_imported", xml)
results["imported_labels"] = labels(xml)[:30]
results["imported"] = pkg_ok(xml) and ("cube20" in joined(xml).lower() or ("не загружена" not in joined(xml) and "not loaded" not in joined(xml).lower() and "Масштаб" in joined(xml)))

if results["imported"]:
    tap_any(xml, ("Копии", "Copies"))
    time.sleep(0.8)
    xml = dump()
    save("r14_copies", xml)
    results["copies_labels"] = labels(xml)
    # try increment copies
    tap_any(xml, ("＋", "+1", "Добавить копию", "Copy"))
    time.sleep(0.8)
    xml = dump()
    save("r15_copied", xml)
    # finish copies if needed
    tap_any(xml, ("Готово", "Done", "Применить"))
    time.sleep(0.5)
    xml = dump()
    # open more / object chooser
    if not tap_any(xml, ("Выбрать объекты",)):
        tap_any(xml, ("Ещё", "More", "⋮"))
        time.sleep(0.7)
        xml = dump()
        save("r16_more", xml)
        results["more_labels"] = labels(xml)
        tap_any(xml, ("Выбрать объекты", "Select objects", "Объекты"))
        time.sleep(0.7)
        xml = dump()
    save("r17_select", xml)
    results["select_labels"] = labels(xml)
    results["all_visible"] = ("Все" in labels(xml)) or ("All" in labels(xml))
    if results["all_visible"]:
        tap_any(xml, ("Все", "All"))
        time.sleep(0.7)
        xml = dump()
        save("r18_all", xml)
        results["all_labels"] = labels(xml)
    else:
        tap_any(xml, ("Отмена", "Cancel", "Готово"))
else:
    results["all_visible"] = False
    if not pkg_ok(dump()):
        sh("shell", "input", "keyevent", "4")

# Fold-width 600dp camera smoke
sh("shell", "wm", "density", "160")
sh("shell", "wm", "size", "600x800")
sh("shell", "settings", "put", "system", "font_scale", "1.3")
time.sleep(1.0)
launch()
xml = dismiss()
save("r19_fold600_start", xml)
nav(xml, ("Печать", "Print"))
time.sleep(1.0)
xml = dump()
save("r20_fold600_print", xml)
tap_any(xml, ("Камера", "Camera"))
time.sleep(1.1)
xml = dump()
save("r21_fold600_camera", xml)
results["fold600_camera"] = labels(xml)
results["fold600_watch"] = ("Смотреть видео" in joined(xml)) or ("Watch video" in joined(xml))
results["fold600_wifi"] = ("Подключить по Wi" in joined(xml))
tap_any(xml, ("Закрыть", "Close"))
time.sleep(0.4)

# restore
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
launch()
xml = dismiss()
save("r99_final", xml)

crash = sh("logcat", "-d", "-t", "150", "AndroidRuntime:E", "*:S")
(out / "remain_crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash
(out / "remain_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("REMAIN_DONE")
print(json.dumps({k: results[k] for k in results if "label" not in k}, ensure_ascii=False, indent=2))
