#!/usr/bin/env python3
"""v0.116 QA continuation — dismiss dialogs, mandatory font matrix."""
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "192.168.3.80:34639"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"
LOG = Path(__file__).resolve().parent / "run_log_b.txt"


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    print(msg)


def adb(*args):
    return subprocess.run(
        [str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=120
    )


def dismiss_lock():
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "keyevent", "224")
    adb("shell", "input", "swipe", "928", "1900", "928", "800", "250")
    time.sleep(0.8)


def dump(name):
    OUT.mkdir(parents=True, exist_ok=True)
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    time.sleep(0.35)
    local = OUT / f"{name}.xml"
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(local)],
        capture_output=True,
    )
    texts, cds = [], []
    if local.exists():
        root = ET.parse(local).getroot()
        for el in root.iter("node"):
            if el.attrib.get("package") != PKG:
                continue
            t = el.attrib.get("text", "")
            if t:
                texts.append(t)
            cd = el.attrib.get("content-desc", "")
            if cd:
                cds.append(cd)
        (OUT / f"{name}.txt").write_text("\n".join(texts), encoding="utf-8")
        (OUT / f"{name}_cd.txt").write_text("\n".join(cds), encoding="utf-8")
    has_app = any(PKG in (local.read_text(encoding="utf-8", errors="ignore") if local.exists() else "") for _ in [0])
    log(f"dump {name} lines={len(texts)} pkg_in_xml={PKG in (local.read_text(encoding='utf-8', errors='ignore') if local.exists() else '')}")
    return local


def nodes(path):
    if not path.exists():
        return []
    return [a for el in ET.parse(path).iter("node") if (a := el.attrib).get("package") == PKG]


def tap_text(path, pattern, max_tries=8):
    rx = re.compile(pattern, re.I)
    for _ in range(max_tries):
        hit = None
        for a in nodes(path):
            t = a.get("text", "") or a.get("content-desc", "")
            if rx.search(t):
                hit = a
                break
        if not hit:
            path = dump("_retap")
            continue
        b = hit.get("bounds", "")
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not m:
            continue
        x = (int(m.group(1)) + int(m.group(3))) // 2
        y = (int(m.group(2)) + int(m.group(4))) // 2
        adb("shell", "input", "tap", str(x), str(y))
        time.sleep(0.7)
        return hit.get("text", "") or hit.get("content-desc", "")
    return None


def back():
    adb("shell", "input", "keyevent", "4")
    time.sleep(0.45)


def font(s):
    adb("shell", "settings", "put", "system", "font_scale", s)
    time.sleep(1.8)


def ensure_app():
    dismiss_lock()
    adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    time.sleep(1.5)
    for _ in range(6):
        p = dump("_ensure")
        if tap_text(p, r"ПОНЯТНО|ОТМЕНА|Отмена|Закрыть"):
            continue
        if nodes(p):
            return
    log("WARN: app nodes sparse")


def env_capture():
    r = adb(
        "shell",
        "cmd",
        "window",
        "displays",
    )
    (OUT / "env_displays.txt").write_text(r.stdout or "", encoding="utf-8")
    r2 = adb("shell", "wm", "size")
    r3 = adb("shell", "wm", "density")
    r4 = adb("shell", "settings", "get", "system", "font_scale")
    (OUT / "env_wm.txt").write_text(
        (r2.stdout or "") + (r3.stdout or "") + "font_scale=" + (r4.stdout or ""),
        encoding="utf-8",
    )


def main():
    LOG.write_text("", encoding="utf-8")
    log("start b")
    adb("shell", "svc", "power", "stayon", "usb")
    ensure_app()
    env_capture()
    dump("env_after_dismiss")

    font("1.15")
    for tab, pat in [
        ("model", r"^Модель$"),
        ("prep", r"^Подготовка$"),
        ("slice", r"^Нарезка$"),
        ("preview", r"^Просмотр$"),
        ("print", r"^Печать$"),
    ]:
        p = dump(f"tab_{tab}_b")
        tap_text(p, pat)
        dump(f"tab_{tab}_b_after")

    p = dump("before_gear")
    tap_text(p, r"^⚙$")
    dump("app_settings_b")
    p = dump("close_settings")
    tap_text(p, r"Закрыть")
    dump("after_settings_b")

    p = dump("before_picker")
    tap_text(p, r"H2C|Bambu|Не подключён")
    dump("printer_picker_b")
    p = dump("before_discover")
    if tap_text(p, r"Найти по Wi"):
        time.sleep(3)
        dump("wifi_discover_b")
    back()
    back()

    p = dump("goto_print")
    tap_text(p, r"^Печать$")
    dump("print_main_b")

    p = dump("wifi_btn")
    tap_text(p, r"Подключить по Wi")
    dump("wifi_connect_b")
    p = dump("disc2")
    if tap_text(p, r"Найти по Wi"):
        time.sleep(4)
        dump("wifi_discover_connect_b")
    p = dump("close_disc")
    tap_text(p, r"Закрыть|Отмена|Искать снова")
    back()

    p = dump("cam_prep")
    tap_text(p, r"^Печать$")
    p = dump("cam_tap")
    tap_text(p, r"^Камера$")
    dump("camera_b")
    p = dump("cam_close")
    tap_text(p, r"Закрыть|Подключить по Wi")
    back()

    p = dump("files_prep")
    tap_text(p, r"^Печать$")
    p = dump("files_tap")
    tap_text(p, r"^Файлы$")
    dump("files_b")
    back()
    back()

    p = dump("upd_prep")
    tap_text(p, r"^v0\.116$")
    time.sleep(2)
    dump("update_b")
    tap_text(dump("upd_close"), r"ОК|Закрыть")
    back()

    font("1.0")
    p = dump("f10_m")
    tap_text(p, r"^Модель$")
    dump("main_font10_b")
    p = dump("f10_p")
    tap_text(p, r"^Печать$")
    dump("print_font10_b")

    font("1.35")
    p = dump("f135_m")
    tap_text(p, r"^Модель$")
    dump("main_font135_b")
    p = dump("f135_p")
    tap_text(p, r"^Печать$")
    dump("print_font135_b")

    for name in ("print_font10_b", "print_font135_b"):
        t = (OUT / f"{name}.txt").read_text(encoding="utf-8") if (OUT / f"{name}.txt").exists() else ""
        log(f"{name}: Состояние={'Состояние' in t}, empty={'Состояние не получено' in t}")

    font("1.15")
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(2.5)
    dismiss_lock()
    dump("cover_folded_b")
  # screencap black test
    adb("shell", "screencap", "-p", "/sdcard/v116.png")
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/v116.png", str(OUT / "screencap_internal.png")],
        capture_output=True,
    )
    cap = OUT / "screencap_internal.png"
    if cap.exists():
        log(f"screencap bytes={cap.stat().st_size}")

    r = adb("shell", "dumpsys", "display")
    (OUT / "display_folded_b.txt").write_text(r.stdout or "", encoding="utf-8")

    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(2.5)
    dismiss_lock()
    ensure_app()
    dump("after_unfold_b")
    font("1.15")
    log("done b")


if __name__ == "__main__":
    main()