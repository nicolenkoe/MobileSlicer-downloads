#!/usr/bin/env python3
"""v0.117 QA supplement — recover app focus, font matrix, update, cover."""
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "RFCX7071S8J"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"
LOG = Path(__file__).resolve().parent / "run_log_supplement.txt"


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    print(msg)


def adb(*args):
    return subprocess.run([str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=120)


def wake():
    adb("shell", "input", "keyevent", "224")
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "swipe", "900", "1600", "900", "400", "200")
    time.sleep(0.6)


def dump(name):
    OUT.mkdir(parents=True, exist_ok=True)
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    time.sleep(0.3)
    local = OUT / f"{name}.xml"
    subprocess.run([str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(local)], capture_output=True)
    texts, cds = [], []
    raw = local.read_text(encoding="utf-8", errors="ignore") if local.exists() else ""
    if local.exists():
        for el in ET.parse(local).getroot().iter("node"):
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
    log(f"{name}: lines={len(texts)} pkg={PKG in raw}")
    return local, texts


def tap_pkg_text(xml_path, pattern):
    rx = re.compile(pattern, re.I)
    for el in ET.parse(xml_path).getroot().iter("node"):
        if el.attrib.get("package") != PKG:
            continue
        t = el.attrib.get("text", "") or el.attrib.get("content-desc", "")
        if not rx.search(t):
            continue
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", el.attrib.get("bounds", ""))
        if not m:
            continue
        x, y = (int(m.group(1)) + int(m.group(3))) // 2, (int(m.group(2)) + int(m.group(4))) // 2
        adb("shell", "input", "tap", str(x), str(y))
        time.sleep(0.8)
        return t
    return None


def nav_print():
    p, _ = dump("sup_nav")
    # bottom tab: highest Y among "Печать"
    best = None
    for el in ET.parse(p).getroot().iter("node"):
        if el.attrib.get("package") != PKG:
            continue
        if el.attrib.get("text") != "Печать":
            continue
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", el.attrib.get("bounds", ""))
        if m:
            y = int(m.group(4))
            if best is None or y > best[0]:
                best = (y, (int(m.group(1)) + int(m.group(3))) // 2, (int(m.group(2)) + int(m.group(4))) // 2)
    if best:
        adb("shell", "input", "tap", str(best[1]), str(best[2]))
        time.sleep(1.2)


def font(s):
    adb("shell", "settings", "put", "system", "font_scale", s)
    time.sleep(1.6)


def main():
    LOG.write_text("", encoding="utf-8")
    adb("shell", "svc", "power", "stayon", "usb")
    wake()
    adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    time.sleep(2)
    p, ts = dump("sup_start")
    if any("Понятно" in t or "ПОНЯТНО" in t for t in ts):
        tap_pkg_text(p, r"Понятно|ПОНЯТНО")

    nav_print()
    p, ts = dump("sup_print")
    tap_pkg_text(p, r"^Камера$")
    time.sleep(1.5)
    p, ts = dump("camera_live_recheck")
    log("camera texts: " + " | ".join(ts[:8]))
    tap_pkg_text(p, r"Закрыть")

    nav_print()
    p, _ = dump("sup_files_prep")
    tap_pkg_text(p, r"^Файлы$")
    time.sleep(1.2)
    dump("files_recheck")
    adb("shell", "input", "keyevent", "4")
    time.sleep(0.5)

    nav_print()
    p, _ = dump("sup_upd")
    tap_pkg_text(p, r"^v0\.117$")
    time.sleep(2.5)
    p, ts = dump("update_recheck")
    log("update: " + " | ".join(ts[:6]))
    tap_pkg_text(p, r"ОК|Закрыть|Позже|Later")

    font("1.0")
    nav_print()
    dump("print_font10_b")
    font("1.35")
    nav_print()
    p, ts = dump("print_font135_b")
    log(f"font135 Состояние={'Состояние' in ts} cd file")
    font("1.15")

    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(2.5)
    wake()
    p, ts = dump("cover_sup")
    log(f"cover pkg_lines={len(ts)}")
    adb("shell", "dumpsys", "display")
    (OUT / "display_cover_sup.txt").write_text(adb("shell", "dumpsys", "display").stdout or "", encoding="utf-8")

    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(2)
    adb("shell", "svc", "power", "stayon", "false")
    adb("shell", "input", "keyevent", "223")
    log("supplement done")


if __name__ == "__main__":
    main()