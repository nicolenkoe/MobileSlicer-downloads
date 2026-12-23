# -*- coding: utf-8 -*-
"""Independent emulator QA for MobileSlicer v0.126. Not a physical Fold test."""
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\emu")
out.mkdir(parents=True, exist_ok=True)
log_path = out / "run_log.txt"
results = {}

def L(msg):
    print(msg, flush=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

def sh(*a, bin=False, timeout=60):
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
    png = sh("exec-out", "screencap", "-p", bin=True, timeout=90)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    else:
        L("PNG_FAIL " + name)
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

def has_any(xml, needles):
    blob = joined(xml)
    return any(n.lower() in blob.lower() for n in needles)

def dismiss(xml=None):
    if xml is None:
        xml = dump()
    labs = labels(xml)
    blob = " | ".join(labs)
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
        if tap_match(xml, "Bambu", exact=True) or tap_any(xml, ("Далее", "Готово", "Выбрать", "Select", "Continue", "Продолжить")):
            time.sleep(1.0)
            xml = dismiss_loop()
            continue
        sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
        time.sleep(1.2)
        xml = dismiss_loop()
    return xml

def nav(xml, names):
    return tap_any(xml, names, prefer_bottom=True)

def reset_wm():
    sh("shell", "wm", "size", "reset")
    sh("shell", "wm", "density", "reset")
    sh("shell", "settings", "put", "system", "font_scale", "1.0")
    sh("shell", "settings", "put", "system", "user_rotation", "0")
    sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
    time.sleep(0.6)

def set_cover(dp_w, font, height=640):
    sh("shell", "wm", "density", "160")
    sh("shell", "wm", "size", f"{dp_w}x{height}")
    sh("shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1.1)

def set_fold(font=1.3):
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

def density():
    raw = sh("shell", "wm", "density")
    m = re.search(r"(\d+)", raw.split("Override")[-1] if "Override" in raw else raw)
    return int(m.group(1)) if m else 160

def screen_size():
    raw = sh("shell", "wm", "size")
    m = re.search(r"(\d+)x(\d+)", raw.split("Override")[-1] if "Override" in raw else raw)
    if not m:
        m = re.search(r"(\d+)x(\d+)", raw)
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)

def camera_dialog_metrics(xml):
    ns = [n for n in nodes(xml) if n["pkg"] == "ru.mobile.slicer"]
    if not ns:
        return {"ok": False, "reason": "no_pkg"}
    title = None
    for n in ns:
        blob = (n["text"] or "") + " " + (n["desc"] or "")
        if "Camera" in blob or "Камера" in blob:
            title = n
            break
    candidates = []
    sw, shgt = screen_size()
    dens = density()
    for n in ns:
        w = n["x2"] - n["x1"]
        h = n["y2"] - n["y1"]
        if w <= 0 or h <= 0:
            continue
        if title and n["x1"] <= title["x1"] and n["x2"] >= title["x2"] and n["y1"] <= title["y1"] and n["y2"] >= title["y2"]:
            if w < sw - 2 or n["x1"] > 0:
                candidates.append(n)
    dlg = min(candidates, key=lambda z: (z["x2"] - z["x1"]) * (z["y2"] - z["y1"])) if candidates else (ns[0] if ns else None)
    if not dlg:
        return {"ok": False, "reason": "no_dialog"}
    dw = dlg["x2"] - dlg["x1"]
    dh = dlg["y2"] - dlg["y1"]
    dp = dens / 160.0
    width_dp = dw / dp
    screen_dp = sw / dp
    ratio = (dw / sw) if sw else 0
    near_full = ratio >= 0.92 and width_dp >= (screen_dp - 24)
    looks_540 = abs(width_dp - 540) <= 8 and screen_dp >= 580
    return {
        "ok": True,
        "screen_px": [sw, shgt],
        "density": dens,
        "screen_dp": round(screen_dp, 1),
        "dialog_bounds": [dlg["x1"], dlg["y1"], dlg["x2"], dlg["y2"]],
        "dialog_w_px": dw,
        "dialog_h_px": dh,
        "dialog_w_dp": round(width_dp, 1),
        "ratio": round(ratio, 3),
        "near_full": near_full,
        "looks_540_cap": looks_540,
        "title": (title["text"] if title else ""),
    }

def swipe_up():
    sw, shgt = screen_size()
    cx = max(80, sw // 2)
    y1 = int(shgt * 0.72)
    y2 = int(shgt * 0.28)
    sh("shell", "input", "swipe", str(cx), str(y1), str(cx), str(y2), "350")
    time.sleep(0.7)

def scroll_until(needles, tag, max_swipes=8):
    xml = dump()
    for i in range(max_swipes + 1):
        if has_any(xml, needles):
            save(f"{tag}_found{i}", xml)
            return xml, True
        save(f"{tag}_scroll{i}", xml)
        swipe_up()
        xml = dump()
    save(f"{tag}_miss", xml)
    return xml, has_any(xml, needles)

def farm_needles():
    return ("Farm", "Ферма", "Refresh farm", "Обновить ферму")

def cloud_needles():
    return ("Internet and cloud", "Интернет и облако")

def more_needles():
    return ("More", "Ещё")

def open_print():
    xml = ensure_app()
    nav(xml, ("Print", "Печать"))
    time.sleep(1.0)
    return dump()

def inspect_farm(tag):
    xml = open_print()
    save(f"{tag}_print0", xml)
    rec = {
        "print0": labels(xml),
        "farm_first": has_any(xml, farm_needles()),
        "skip_visible": has_any(xml, ("Skip object", "Пропустить объект")),
    }
    xml, found = scroll_until(farm_needles(), f"{tag}_farm")
    rec["farm_found"] = found
    rec["farm_labels"] = labels(xml)
    rec["groups"] = {
        "printing": has_any(xml, ("Printing", "Печатают")),
        "idle": has_any(xml, ("Idle", "Свободны")),
        "noconnection": has_any(xml, ("No connection", "Нет связи")),
        "other": has_any(xml, ("Other brands", "Другие марки")),
    }
    rec["cards"] = [t for t in labels(xml) if "Bambu Lab" in t or "Anycubic" in t or "Kobra" in t]
    rec["refresh"] = has_any(xml, ("Refresh farm", "Обновить ферму", "Checking the farm", "Проверяем ферму"))
    rec["no_print_from_farm"] = has_any(xml, ("Printing is not started from here", "Печать отсюда не запускается"))
    rec["connect_hint"] = has_any(xml, (
        "Not connected", "Не подключён", "tap to select and connect", "нажмите, чтобы выбрать",
        "Connect over Wi", "Подключить по Wi", "Need the code", "Нужен код",
        "Refresh farm", "Обновить ферму",
    ))
    rec["pkg"] = pkg_ok(xml)
    L("FARM_REC " + tag + " " + json.dumps({k: rec[k] for k in rec if k not in ("print0", "farm_labels")}, ensure_ascii=False))
    return rec, xml

def open_camera_gate(tag):
    xml = open_print()
    save(f"{tag}_print", xml)
    rec = {
        "print_labels": labels(xml),
        "camera_btn": any(t in labels(xml) for t in ("Camera", "Камера")),
        "connect": wifi_action(xml),
    }
    if not rec["camera_btn"]:
        xml, _ = scroll_until(("Camera", "Камера"), f"{tag}_camscroll", max_swipes=6)
        rec["camera_btn"] = any(t in labels(xml) for t in ("Camera", "Камера"))
        rec["print_labels"] = labels(xml)
    if rec["camera_btn"]:
        tap_any(xml, ("Камера", "Camera"))
        time.sleep(1.3)
        xml = dump()
        save(f"{tag}_camera", xml)
        rec["camera_labels"] = labels(xml)
        rec["watch"] = not watch_absent(xml)
        rec["wifi"] = wifi_action(xml)
        rec["close"] = any(t in labels(xml) for t in ("Close", "Закрыть"))
        rec["reason"] = has_any(xml, ("First connect the printer over Wi", "Сначала подключите принтер по Wi"))
        rec["metrics"] = camera_dialog_metrics(xml)
        rec["pkg"] = pkg_ok(xml)
        tap_any(xml, ("Close", "Закрыть")) or back()
        time.sleep(0.5)
    else:
        rec["metrics"] = {"ok": False, "reason": "no_camera_btn"}
    L("CAM_REC " + tag + " " + json.dumps({k: rec[k] for k in rec if k not in ("print_labels", "camera_labels")}, ensure_ascii=False))
    return rec

if log_path.exists():
    log_path.unlink()
reset_wm()
sh("logcat", "-c")
results["wm_default"] = sh("shell", "wm", "size").strip() + " / " + sh("shell", "wm", "density").strip()
results["font_default"] = sh("shell", "settings", "get", "system", "font_scale").strip()
results["locale"] = sh("shell", "settings", "get", "system", "system_locales").strip()
installed = sh("shell", "dumpsys", "package", "ru.mobile.slicer")
results["versionName"] = "0.126" if "versionName=0.126" in installed else "MISMATCH"
results["versionCode"] = "126" if "versionCode=126" in installed else "MISMATCH"

launch()
xml = dump()
save("00_launch", xml)
labs0 = labels(xml)
results["whatsnew_raw"] = labs0[:40]
results["whatsnew_shown"] = any(("What's new" in t) or ("Что нового" in t) for t in labs0)
xml = dismiss_loop()
xml = ensure_app()
save("01_after_dismiss", xml)
results["pkg_after_start"] = pkg_ok(xml)
results["ui_lang_sample"] = labels(xml)[:20]
results["skip_on_launch"] = has_any(xml, ("Skip object", "Пропустить объект"))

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
results["fs3d_has_collapse"] = any("Свернуть" in t or "Collapse" in t for t in fs_labels)
back()
xml = dismiss_loop()
save("model_after_fs_back", xml)

results["farm_default"], farm_xml = inspect_farm("default")
# Refresh farm: status only, no print start
if results["farm_default"].get("refresh"):
    tap_any(farm_xml, ("Refresh farm", "Обновить ферму"))
    time.sleep(2.0)
    xml = dump()
    save("farm_after_refresh", xml)
    blob = joined(xml)
    results["farm_refresh_labels"] = labels(xml)
    results["farm_refresh_started_print"] = any(x in blob for x in (
        "Print started", "Печать запущена", "Sending", "Отправка на печать начата",
        "Start print", "Начать печать",
    )) and ("Printing" in blob or "Печать" in blob)
    results["farm_refresh_pkg"] = pkg_ok(xml)
    results["farm_refresh_still_farm"] = has_any(xml, farm_needles())
else:
    results["farm_refresh_labels"] = []
    results["farm_refresh_started_print"] = False

# Tap a disconnected printer card
xml = dump()
if not has_any(xml, farm_needles()):
    xml, _ = scroll_until(farm_needles(), "cardtap_farm")
card = None
for needle in ("Bambu Lab A1", "Anycubic", "Kobra", "Bambu Lab H2C"):
    if tap_match(xml, needle):
        card = needle
        break
time.sleep(1.1)
xml = dump()
save("farm_card_tap", xml)
results["farm_card_tap"] = {
    "card": card,
    "labels": labels(xml),
    "wifi_or_select": wifi_action(xml) or has_any(xml, ("Connect", "Подключение", "Printer list", "Список принтеров", "Мои принтеры", "My printers")),
    "pkg": pkg_ok(xml),
}
if wifi_action(xml) or has_any(xml, ("Connect ·", "Подключение")):
    tap_any(xml, ("CANCEL", "Cancel", "ОТМЕНА", "Отмена", "Close", "Закрыть")) or back()
    time.sleep(0.5)
else:
    back()
    time.sleep(0.4)

# Printer picker from header
xml = open_print()
if tap_any(xml, ("Printer list", "Список принтеров", "Bambu Lab H2C", "H2C")):
    time.sleep(1.0)
    xml = dump()
    save("printers", xml)
    results["printers_labels"] = labels(xml)
    results["printers_cards"] = sum(1 for t in labels(xml) if "Bambu Lab" in t or "Anycubic" in t)
    back()
    time.sleep(0.5)

# Extras / cloud
xml = open_print()
xml, more_found = scroll_until(more_needles() + cloud_needles(), "more")
results["more_found"] = more_found or has_any(xml, more_needles())
if has_any(xml, more_needles()) and not has_any(xml, cloud_needles()):
    tap_any(xml, more_needles())
    time.sleep(0.8)
    xml = dump()
    save("more_open", xml)
results["more_labels"] = labels(xml)
if not has_any(xml, cloud_needles()):
    xml, _ = scroll_until(cloud_needles(), "cloudseek")
if tap_any(xml, cloud_needles()):
    time.sleep(1.0)
    xml = dump()
    save("cloud_panel", xml)
    results["cloud_labels"] = labels(xml)
    results["cloud_honest"] = has_any(xml, (
        "does not provide an official cloud login",
        "Официального облачного входа",
        "Bambu Connect is computer-only",
        "Bambu Connect есть только на компьютере",
    ))
    results["cloud_handy_btn"] = has_any(xml, ("Open Bambu Handy", "Открыть Bambu Handy"))
    results["cloud_wifi_btn"] = wifi_action(xml)
    results["cloud_close_btn"] = has_any(xml, ("Close", "Закрыть"))
    results["cloud_metrics"] = camera_dialog_metrics(xml)
    # Handy missing path
    if results["cloud_handy_btn"]:
        tap_any(xml, ("Open Bambu Handy", "Открыть Bambu Handy"))
        time.sleep(2.2)
        xml = dump()
        save("handy_missing", xml)
        results["handy_labels"] = labels(xml)
        results["handy_pkg"] = "package=" in xml
        results["handy_left_app"] = not pkg_ok(xml)
        results["handy_play"] = "vending" in xml or has_any(xml, ("Google Play", "Play Store", "Bambu Handy", "Install"))
        results["handy_fallback_dialog"] = has_any(xml, ("did not open", "не открылся", "Install the official"))
        back()
        time.sleep(0.8)
        xml = ensure_app()
        xml = open_print()
        xml, _ = scroll_until(more_needles() + cloud_needles(), "more2")
        if has_any(xml, more_needles()) and not has_any(xml, cloud_needles()):
            tap_any(xml, more_needles())
            time.sleep(0.7)
            xml = dump()
        if tap_any(xml, cloud_needles()):
            time.sleep(0.9)
            xml = dump()
            save("cloud_panel_again", xml)
    if wifi_action(xml):
        tap_any(xml, ("Connect over Wi", "Подключить по Wi"))
        time.sleep(1.1)
        xml = dump()
        save("cloud_wifi_dialog", xml)
        results["cloud_wifi_labels"] = labels(xml)
        results["cloud_wifi_opened"] = has_any(xml, ("Find", "Найти", "Serial", "Серийный", "Access code", "Код с экрана", "Connect ·", "Подключение"))
        tap_any(xml, ("CANCEL", "Cancel", "ОТМЕНА", "Отмена", "Close", "Закрыть")) or back()
        time.sleep(0.5)
        xml = dump()
        # reopen cloud to test Close
        xml = open_print()
        xml, _ = scroll_until(more_needles() + cloud_needles(), "more3")
        if has_any(xml, more_needles()) and not has_any(xml, cloud_needles()):
            tap_any(xml, more_needles())
            time.sleep(0.7)
            xml = dump()
        tap_any(xml, cloud_needles())
        time.sleep(0.8)
        xml = dump()
    if has_any(xml, ("Close", "Закрыть")):
        tap_any(xml, ("Close", "Закрыть"))
        time.sleep(0.6)
        xml = dump()
        save("cloud_after_close", xml)
        results["cloud_closed"] = pkg_ok(xml) and not has_any(xml, ("does not provide an official cloud login", "Официального облачного входа"))
else:
    results["cloud_labels"] = labels(xml)
    results["cloud_honest"] = False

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

results["camera_default"] = open_camera_gate("default")
results["fs_ori_portrait"] = try_fullscreen_orientation("fs_port")
results["skip_visible_print"] = has_any(dump(), ("Skip object", "Пропустить объект"))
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
results["update_no_download"] = (
    ("Nothing downloaded" in ublob)
    or ("No download was started" in ublob)
    or ("Ничего не скачано" in ublob)
    or ("Update not required" in ublob)
    or ("Up to date" in ublob)
    or ("Обновление не требуется" in ublob)
    or ("latest" in ublob.lower())
    or ("самая свежая" in ublob)
)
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
# cloud on fold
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

sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "settings", "put", "system", "user_rotation", "1")
time.sleep(1.4)
launch()
xml = dismiss_loop()
xml = ensure_app()
save("land_start", xml)
results["land_wm"] = sh("shell", "wm", "size").strip()
results["land_rotation"] = sh("shell", "settings", "get", "system", "user_rotation").strip()
xml = dump()
rot = re.search(r'rotation="(\d+)"', xml)
results["land_xml_rotation"] = rot.group(1) if rot else "?"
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
(out / "results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
L("QA126_DONE")
print("OK")
