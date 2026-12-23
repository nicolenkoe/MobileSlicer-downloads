#!/usr/bin/env python3
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "192.168.3.80:34639"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"

def adb(*args):
    subprocess.run([str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=120)

def dismiss_lock():
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "keyevent", "224")
    adb("shell", "input", "swipe", "928", "1900", "928", "800", "250")
    time.sleep(1)

def dump(name):
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    time.sleep(0.4)
    local = OUT / f"{name}.xml"
    subprocess.run([str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(local)], capture_output=True)
    texts = []
    if local.exists():
        for el in ET.parse(local).iter("node"):
            if el.attrib.get("package") == PKG:
                t = el.attrib.get("text", "")
                if t:
                    texts.append(t)
        (OUT / f"{name}.txt").write_text("\n".join(texts), encoding="utf-8")
    return local

def slicer_nodes(path):
    if not path.exists():
        return []
    out = []
    for el in ET.parse(path).iter("node"):
        if el.attrib.get("package") == PKG:
            out.append(el.attrib)
    return out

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

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    adb("shell", "svc", "power", "stayon", "usb")
    dismiss_lock()
    adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    time.sleep(2)
    # close stray dialogs
    for _ in range(2):
        p = dump("_cleanup")
        if tap_pat(p, r"ОТМЕНА|Отмена|Закрыть"):
            continue
        break

    font("1.15")
    dump("p02_fold_main_sw599_font115")

    for tab, pat in [
        ("model", r"^Модель$"),
        ("prep", r"^Подготовка$"),
        ("slice", r"^Нарезка$"),
        ("preview", r"^Просмотр$"),
        ("print", r"^Печать$"),
    ]:
        tap_pat_retry(pat)
        dump(f"p03_tab_{tab}_font115")

    tap_pat_retry(r"^⚙$")
    dump("p04_app_settings_font115")
    tap_pat_retry(r"Закрыть")
    dump("p05_after_settings")

    tap_pat_retry(r"H2C")
    dump("p06_printer_picker")
    tap_pat_retry(r"Найти по Wi")
    time.sleep(2)
    dump("p07_discover_from_picker")
    back(); back()

    tap_pat_retry(r"^Печать$")
    dump("p08_print_tab")
    tap_pat_retry(r"Подключить по Wi|Данные подключения")
    dump("p09_wifi_connect_dialog")
    tap_pat_retry(r"Найти по Wi")
    time.sleep(4)
    dump("p10_wifi_discover_result")
    tap_pat_retry(r"Искать снова|Закрыть|Отмена")
    back()

    tap_pat_retry(r"^Печать$")
    tap_pat_retry(r"Камера")
    dump("p11_camera_dialog")
    tap_pat_retry(r"Закрыть")
    back()

    tap_pat_retry(r"^v0\.115$")
    time.sleep(2)
    dump("p12_update_check")

    font("1.0")
    tap_pat_retry(r"^Модель$")
    dump("p13_main_font10")
    tap_pat_retry(r"^Печать$")
    dump("p14_print_font10")

    font("1.35")
    tap_pat_retry(r"^Модель$")
    dump("p15_main_font135")
    tap_pat_retry(r"^Печать$")
    dump("p16_print_font135")

    font("1.15")
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(3)
    dismiss_lock()
    dump("p17_cover_folded_attempt")

    print("done")

if __name__ == "__main__":
    main()