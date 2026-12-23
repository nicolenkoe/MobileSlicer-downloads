#!/usr/bin/env python3
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "192.168.3.80:34639"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"


def adb(*a):
    subprocess.run([str(ADB), "-s", SERIAL, *a], capture_output=True, text=True, timeout=90)


def unlock():
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "keyevent", "224")
    adb("shell", "input", "swipe", "928", "1900", "928", "800", "250")
    time.sleep(0.7)


def dump(name):
    OUT.mkdir(parents=True, exist_ok=True)
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    time.sleep(0.3)
    loc = OUT / f"{name}.xml"
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(loc)], capture_output=True
    )
    texts, cds = [], []
    if loc.exists():
        for el in ET.parse(loc).iter("node"):
            if el.attrib.get("package") != PKG:
                continue
            if el.attrib.get("text"):
                texts.append(el.attrib["text"])
            if el.attrib.get("content-desc"):
                cds.append(el.attrib["content-desc"])
    (OUT / f"{name}.txt").write_text("\n".join(texts), encoding="utf-8")
    (OUT / f"{name}_cd.txt").write_text("\n".join(cds), encoding="utf-8")
    return texts


def tap(rx):
    p = OUT / "_once.xml"
    adb("shell", "uiautomator", "dump", "/sdcard/u.xml")
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/u.xml", str(p)], capture_output=True
    )
    pat = re.compile(rx, re.I)
    for el in ET.parse(p).iter("node"):
        if el.attrib.get("package") != PKG:
            continue
        t = el.attrib.get("text", "")
        if not pat.search(t):
            continue
        b = el.attrib.get("bounds", "")
        m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", b)
        if not m:
            continue
        x = (int(m.group(1)) + int(m.group(3))) // 2
        y = (int(m.group(2)) + int(m.group(4))) // 2
        adb("shell", "input", "tap", str(x), str(y))
        time.sleep(0.8)
        return True
    return False


def font(s):
    adb("shell", "settings", "put", "system", "font_scale", s)
    time.sleep(1.5)


def open_app():
    unlock()
    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(1)
    unlock()
    adb("shell", "am", "start", "-n", f"{PKG}/.MainActivity")
    time.sleep(1.2)
    for _ in range(4):
        if tap(r"ПОНЯТНО"):
            continue
        break


def go_print():
    for _ in range(5):
        texts = dump("_nav")
        if "Печать" in texts and "Модель" in texts:
            tap(r"^Печать$")
            return dump("print_after_nav")
        open_app()
    return []


def scenario(scale, tag):
    font(scale)
    open_app()
    texts = go_print()
    dump(f"print_font{tag}")
    ok_title = "Состояние" in texts or "Состояние" in (OUT / f"print_font{tag}.txt").read_text(
        encoding="utf-8"
    )
    body = (OUT / f"print_font{tag}.txt").read_text(encoding="utf-8")
    ok_empty = "Состояние не получено" in body or "Состояние не получено" in (
        OUT / f"print_font{tag}_cd.txt"
    ).read_text(encoding="utf-8")
    print(f"font {scale}: title={ok_title} status={ok_empty}")


def cover():
    font("1.15")
    open_app()
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(2.5)
    unlock()
    texts = dump("cover_folded")
    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(2)
    print("cover nodes", len(texts))


def main():
    scenario("1.0", "10")
    scenario("1.35", "135")
    # quick regress paths on font 1.15
    font("1.15")
    open_app()
    go_print()
    tap(r"Подключить по Wi")
    dump("wifi_connect")
    tap(r"Найти по Wi")
    time.sleep(3)
    dump("wifi_discover")
    adb("shell", "input", "keyevent", "4")
    adb("shell", "input", "keyevent", "4")
    go_print()
    tap(r"^Камера$")
    dump("camera")
    adb("shell", "input", "keyevent", "4")
    go_print()
    tap(r"^Файлы$")
    dump("files")
    adb("shell", "input", "keyevent", "4")
    go_print()
    tap(r"^v0\.116$")
    time.sleep(2)
    dump("update")
    cover()
    adb("shell", "screencap", "-p", "/sdcard/v116.png")
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/v116.png", str(OUT / "screencap_internal.png")],
        capture_output=True,
    )
    p = OUT / "screencap_internal.png"
    if p.exists():
        print("screencap", p.stat().st_size)


if __name__ == "__main__":
    main()