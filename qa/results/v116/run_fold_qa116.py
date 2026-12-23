#!/usr/bin/env python3
"""Independent QA v0.116 — Fold6 SM-F956B physical smoke."""
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "192.168.3.80:34639"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"
LOG = Path(__file__).resolve().parent / "run_log.txt"


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    print(msg)


def adb(*args):
    r = subprocess.run(
        [str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=120
    )
    return r


def dismiss_lock():
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "keyevent", "224")
    adb("shell", "input", "swipe", "928", "1900", "928", "800", "250")
    time.sleep(1)


def dump(name):
    OUT.mkdir(parents=True, exist_ok=True)
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    time.sleep(0.4)
    local = OUT / f"{name}.xml"
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(local)],
        capture_output=True,
    )
    texts, cds = [], []
    if local.exists():
        for el in ET.parse(local).iter("node"):
            if el.attrib.get("package") == PKG:
                t = el.attrib.get("text", "")
                if t:
                    texts.append(t)
                cd = el.attrib.get("content-desc", "")
                if cd:
                    cds.append(cd)
        (OUT / f"{name}.txt").write_text("\n".join(texts), encoding="utf-8")
        (OUT / f"{name}_cd.txt").write_text("\n".join(cds), encoding="utf-8")
    return local


def slicer_nodes(path):
    if not path.exists():
        return []
    return [el.attrib for el in ET.parse(path).iter("node") if el.attrib.get("package") == PKG]


def tap_pat(path, pattern):
    rx = re.compile(pattern, re.I)
    for a in slicer_nodes(path):
        t = a.get("text", "")
        if not rx.search(t):
            continue
        b = a.get("bounds", "")
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not m:
            continue
        x = (int(m.group(1)) + int(m.group(3))) // 2
        y = (int(m.group(2)) + int(m.group(4))) // 2
        adb("shell", "input", "tap", str(x), str(y))
        time.sleep(0.8)
        return t
    return None


def tap_pat_retry(pattern, n=12):
    for _ in range(n):
        p = dump("_tap")
        if tap_pat(p, pattern):
            return True
        time.sleep(0.25)
    return False


def back():
    adb("shell", "input", "keyevent", "4")
    time.sleep(0.5)


def font(s):
    adb("shell", "settings", "put", "system", "font_scale", s)
    time.sleep(2)


def has_strings(name, *need):
    p = OUT / f"{name}.txt"
    if not p.exists():
        return False
    body = p.read_text(encoding="utf-8")
    return all(n in body for n in need)


def main():
    LOG.write_text("", encoding="utf-8")
    log("start v116 qa")
    adb("shell", "svc", "power", "stayon", "usb")
    dismiss_lock()
    adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    time.sleep(2)
    for _ in range(2):
        p = dump("_cleanup")
        if tap_pat(p, r"ОТМЕНА|Отмена|Закрыть"):
            continue
        break

    font("1.15")
    dump("env_device")

    for tab, pat in [
        ("model", r"^Модель$"),
        ("prep", r"^Подготовка$"),
        ("slice", r"^Нарезка$"),
        ("preview", r"^Просмотр$"),
        ("print", r"^Печать$"),
    ]:
        tap_pat_retry(pat)
        dump(f"tab_{tab}_font115")

    tap_pat_retry(r"^⚙$")
    dump("app_settings_font115")
    tap_pat_retry(r"Закрыть")
    dump("after_settings")

    tap_pat_retry(r"H2C|Bambu|принтер|Не подключён")
    dump("printer_picker")
    tap_pat_retry(r"Найти по Wi")
    time.sleep(3)
    dump("wifi_discover")
    back()
    back()

    tap_pat_retry(r"^Печать$")
    dump("print_main_font115")
    tap_pat_retry(r"Подключить по Wi|Данные подключения")
    dump("wifi_connect_dialog")
    tap_pat_retry(r"Найти по Wi")
    time.sleep(4)
    dump("wifi_discover_from_connect")
    tap_pat_retry(r"Искать снова|Закрыть|Отмена")
    back()

    tap_pat_retry(r"^Печать$")
    tap_pat_retry(r"Камера")
    dump("camera_dialog")
    tap_pat_retry(r"Закрыть|Подключить")
    back()

    tap_pat_retry(r"Файлы")
    dump("files_path")
    back()

    tap_pat_retry(r"^v0\.116$")
    time.sleep(2)
    dump("update_check")

    font("1.0")
    tap_pat_retry(r"^Модель$")
    dump("main_font10")
    tap_pat_retry(r"^Печать$")
    dump("print_font10")

    font("1.35")
    tap_pat_retry(r"^Модель$")
    dump("main_font135")
    tap_pat_retry(r"^Печать$")
    dump("print_font135")

    log(
        "font10 print keys: "
        + str(has_strings("print_font10", "Состояние", "Состояние не получено"))
    )
    log(
        "font135 print keys: "
        + str(has_strings("print_font135", "Состояние", "Состояние не получено"))
    )

    font("1.15")
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(3)
    dismiss_lock()
    dump("cover_folded_attempt")
    r = adb("shell", "dumpsys", "display")
    (OUT / "display_folded.txt").write_text(r.stdout or "", encoding="utf-8")

    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(3)
    dismiss_lock()
    dump("after_unfold")

    font("1.15")
    log("done")


if __name__ == "__main__":
    main()