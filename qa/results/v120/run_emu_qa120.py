# -*- coding: utf-8 -*-
"""Independent emulator QA for MobileSlicer v0.120. Not a physical Fold test."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v120\emu")
out.mkdir(parents=True, exist_ok=True)
log_path = out / "run_log.txt"
results = {}

def L(msg):
    print(msg, flush=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

def sh(*a, bin=False, timeout=40):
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
    found = []
    for m in re.finditer(
        r'<node[^>]*?(?:text="([^"]*)")?[^>]*?(?:content-desc="([^"]*)")?[^>]*?package="([^"]*)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',
        xml,
    ):
        found.append(m)
    # fallback simpler parse
    items = []
    for m in re.finditer(r"<node [^>]*>", xml):
        tag = m.group(0)
        def attr(name):
            mm = re.search(rf'{name}="([^"]*)"', tag)
            return mm.group(1) if mm else ""
        b = re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', tag)
        if not b:
            continue
        items.append({
            "text": attr("text"),
            "desc": attr("content-desc"),
            "pkg": attr("package"),
            "cls": attr("class"),
            "click": attr("clickable"),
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
    L(f"SAVE {name} n={len(labels(xml))} pkg={pkg_ok(xml)}")
    return xml

def tap_xy(x, y):
    sh("shell", "input", "tap", str(int(x)), str(int(y)))

def tap_match(xml, needle, pkg="ru.mobile.slicer", exact=False, prefer_bottom=False):
    hits = []
    for n in nodes(xml):
        if pkg and n["pkg"] != pkg:
            continue
        blob = n["text"] or n["desc"]
        ok = (blob == needle) if exact else (needle.lower() in blob.lower() if blob else False)
        if ok:
            hits.append(n)
    if not hits:
        L("MISS " + needle)
        return False
    if prefer_bottom:
        hits.sort(key=lambda n: n["y1"])
        n = hits[-1]
    else:
        n = hits[0]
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

def dismiss(xml):
    labs = labels(xml)
    joined = " | ".join(labs)
    for lab in ("ПОНЯТНО", "Понятно", "GOT IT", "Got it", "OK", "ОК", "Continue", "Продолжить", "Close app", "Wait"):
        if any(lab.lower() == t.lower() or lab.lower() in t.lower() for t in labs):
            if tap_match(xml, lab, pkg=None):
                time.sleep(0.8)
                return True
    if "isn't responding" in joined or "не отвечает" in joined:
        tap_any(xml, ("Close app", "Закрыть приложение", "Wait", "Подождать"), pkg=None)
        time.sleep(1)
        return True
    return False

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.4)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.4)

def ensure_app():
    xml = dump()
    for _ in range(6):
        if dismiss(xml):
            xml = dump()
            continue
        if pkg_ok(xml) and any(t in labels(xml) for t in ("Печать", "Print", "Модель", "Model")):
            return xml
        # theme chooser
        if tap_any(xml, ("Bambu", "Далее", "Готово", "Выбрать", "Select")):
            time.sleep(1)
            xml = dump()
            continue
        break
    return xml

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

def joined(xml):
    return " | ".join(labels(xml))

def crash_buf():
    return sh("logcat", "-d", "-t", "80", "AndroidRuntime:E", "*:S")

def reset_wm():
    sh("shell", "wm", "size", "reset")
    sh("shell", "wm", "density", "reset")
    sh("shell", "settings", "put", "system", "font_scale", "1.0")

def set_cover(dp_w, font, height=640):
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", f"{dp_w}x{height}")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.0)

# ---------- start ----------
if log_path.exists():
    log_path.unlink()
reset_wm()
sh("logcat", "-c")
launch()
xml = dump()
save("00_launch", xml)
for _ in range(5):
    if dismiss(xml):
        xml = dump()
    else:
        break
xml = ensure_app()
save("01_after_dismiss", xml)
results["whatsnew_or_start"] = labels(xml)[:40]
results["pkg_after_start"] = pkg_ok(xml)

# language: keep current, record
results["start_labels"] = labels(xml)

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
    hit = nav(xml, names)
    time.sleep(1.1)
    xml = dump()
    save(f"tab_{key}", xml)
    tab_ok[key] = bool(hit) and pkg_ok(xml) and len(labels(xml)) >= 4
    L(f"TAB {key} hit={hit} ok={tab_ok[key]} sample={labels(xml)[:12]}")
results["tabs"] = tab_ok

# 3D fullscreen on Model
xml = dump()
nav(xml, ("Модель", "Model"))
time.sleep(1.0)
xml = dump()
save("model_before_fs", xml)
fs = tap_any(xml, ("Развернуть 3D-просмотр на весь экран", "Deploy a full-screen 3D view", "⛶"))
time.sleep(1.0)
xml = dump()
save("model_fullscreen", xml)
fs_labels = labels(xml)
results["fs3d_open"] = bool(fs) and (
    any("Свернуть" in t or "Collapse" in t or "full" in t.lower() or "весь экран" in t.lower() or t == "⛶" for t in fs_labels)
    or "⛶ Свернуть" in joined(xml)
    or any("Закрыть полноэкранный" in t or "Close full" in t for t in fs_labels)
)
# collapse via Back
sh("shell", "input", "keyevent", "4")
time.sleep(0.8)
xml = dump()
save("model_after_fs_back", xml)
results["fs3d_back"] = pkg_ok(xml) and any(t in labels(xml) for t in ("Модель", "Model", "Печать", "Print"))
results["fs3d_labels"] = fs_labels[:30]

# Print -> Camera gate
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(1.1)
xml = dump()
save("print_main", xml)
cam = tap_any(xml, ("Камера", "Camera", "▣ Камера", "Printer camera"))
time.sleep(1.3)
xml = dump()
save("camera_dialog", xml)
cam_join = joined(xml)
results["camera_opened"] = bool(cam) and ("Камера" in cam_join or "Camera" in cam_join)
results["watch_video_present"] = ("Смотреть видео" in cam_join) or ("Watch video" in cam_join)
results["wifi_action"] = ("Подключить по Wi" in cam_join) or ("Connect" in cam_join and "Wi" in cam_join) or ("Wi-Fi" in cam_join) or ("Wi‑Fi" in cam_join)
results["camera_dead_end_ok_only"] = results["camera_opened"] and (not results["wifi_action"]) and (("Сначала" in cam_join) or ("Connect" in cam_join) or ("Wi" in cam_join) or ("принтер" in cam_join.lower()) or ("printer" in cam_join.lower()))
results["camera_labels"] = labels(xml)
# Problem→Action: tap Wi-Fi connect if present
wifi_tapped = False
if results["wifi_action"]:
    wifi_tapped = bool(tap_any(xml, ("Подключить по Wi", "Connect via Wi", "Connect over Wi", "Wi‑Fi", "Wi-Fi")))
    time.sleep(1.2)
    xml = dump()
    save("camera_wifi_action", xml)
    results["wifi_dialog_labels"] = labels(xml)
    results["wifi_dialog_opened"] = any(
        k in joined(xml) for k in ("Найти", "Find", "Адрес", "Address", " serial", "Серийный", "Connect", "Подключ")
    )
    # close connect dialog
    tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.7)
else:
    tap_any(xml, ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
    time.sleep(0.6)
results["wifi_tapped"] = wifi_tapped

# Files gate adjacent
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(0.8)
xml = dump()
files = tap_any(xml, ("Файлы", "Files"))
time.sleep(1.1)
xml = dump()
save("files_gate", xml)
fj = joined(xml)
results["files_opened"] = bool(files)
results["files_action"] = ("Подключить" in fj) or ("Connect" in fj) or ("Wi" in fj) or ("сначала" in fj.lower()) or ("printer" in fj.lower())
tap_any(xml, ("Закрыть", "Close", "Отмена", "Cancel")) or sh("shell", "input", "keyevent", "4")
time.sleep(0.6)

# Settings visual
xml = dump()
if not tap_any(xml, ("⚙", "Настройки", "Settings")):
    # gear often content-desc
    tap_match(xml, "⚙", pkg="ru.mobile.slicer")
time.sleep(1.0)
xml = dump()
save("settings", xml)
results["settings_labels"] = labels(xml)[:40]
# language screen if reachable
if tap_any(xml, ("Язык", "Language")):
    time.sleep(0.8)
    xml = dump()
    save("language", xml)
    tap_any(xml, ("Отмена", "Cancel", "Русский"))
    time.sleep(0.5)
    xml = dump()
    if tap_any(xml, ("Русский",)):
        time.sleep(1.2)
        xml = dump()
        save("after_ru", xml)
        results["switched_ru"] = True
    else:
        sh("shell", "input", "keyevent", "4")
        time.sleep(0.4)
tap_any(dump(), ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
time.sleep(0.5)

# If still English, force Russian via settings for remaining claimed-copy checks
xml = dump()
if not any(t in labels(xml) for t in ("Печать", "Модель")):
    if tap_any(xml, ("⚙",)):
        time.sleep(0.8)
        xml = dump()
        if tap_any(xml, ("Language", "Язык")):
            time.sleep(0.7)
            xml = dump()
            save("language2", xml)
            tap_any(xml, ("Русский",))
            time.sleep(1.2)
            xml = ensure_app()
            save("after_ru2", xml)

# Re-check camera in Russian if possible
xml = dump()
nav(xml, ("Печать", "Print"))
time.sleep(1.0)
xml = dump()
save("print_ru_or_cur", xml)
tap_any(xml, ("Камера", "Camera"))
time.sleep(1.2)
xml = dump()
save("camera_dialog_2", xml)
cj = joined(xml)
results["camera2_labels"] = labels(xml)
results["watch_video_present_2"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
results["wifi_action_2"] = ("Подключить по Wi" in cj) or ("Connect" in cj and "Wi" in cj)
tap_any(xml, ("Закрыть", "Close")) or sh("shell", "input", "keyevent", "4")
time.sleep(0.5)

# Update check: tap version
xml = dump()
ver = tap_any(xml, ("v0.120", "0.120"))
time.sleep(3.5)
xml = dump()
save("update_check", xml)
uj = joined(xml)
results["update_tapped"] = bool(ver)
results["update_labels"] = labels(xml)
results["update_no_download_old"] = (
    ("не требуется" in uj.lower())
    or ("not required" in uj.lower())
    or ("самая свежая" in uj.lower())
    or ("latest" in uj.lower())
    or ("Ничего не скачано" in uj)
    or ("Nothing" in uj and "download" in uj.lower())
    or ("v0.120" in uj and ("не требуется" in uj or "not required" in uj.lower() or "свежая" in uj))
)
results["update_offered_download"] = ("Скачать" in uj) or ("Download" in uj) or ("Обновить" in uj and "Доступна" in uj)
tap_any(xml, ("ОК", "OK", "Позже", "Later", "Отмена", "Cancel"))
time.sleep(0.5)

# crash
crash = crash_buf()
(out / "crash.txt").write_text(crash, encoding="utf-8")
results["crash_fatal"] = "FATAL EXCEPTION" in crash and "ru.mobile.slicer" in crash

(out / "smoke_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("SMOKE_DONE " + json.dumps({k: results[k] for k in results if not str(k).endswith("labels")}, ensure_ascii=False))
print("OK")
