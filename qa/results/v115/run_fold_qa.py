#!/usr/bin/env python3
"""Independent QA helper: UIAutomator dumps + taps on Fold6 via adb Wi-Fi."""
import re
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "192.168.3.80:34639"
OUT = Path(__file__).resolve().parent / "screens"
OUT.mkdir(parents=True, exist_ok=True)
LOG = []

def adb(*args):
    r = subprocess.run([str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=120)
    if r.returncode != 0 and r.stderr.strip():
        LOG.append(f"adb err: {' '.join(args)} -> {r.stderr.strip()[:200]}")
    return r.stdout + r.stderr

def dump_xml(name: str) -> Path:
    adb("shell", "uiautomator", "dump", "/sdcard/uidump.xml")
    time.sleep(0.5)
    local = OUT / f"{name}.xml"
    subprocess.run([str(ADB), "-s", SERIAL, "pull", "/sdcard/uidump.xml", str(local)],
                   capture_output=True, timeout=60)
    return local

def nodes(path: Path):
    if not path.exists():
        return []
    tree = ET.parse(path)
    out = []
    for el in tree.iter("node"):
        t = el.attrib.get("text", "")
        cd = el.attrib.get("content-desc", "")
        b = el.attrib.get("bounds", "")
        if t or cd:
            out.append((t, cd, b, el.attrib.get("clickable", "false")))
    return out

def find(path: Path, pattern: str):
    rx = re.compile(pattern, re.I)
    for t, cd, b, click in nodes(path):
        if rx.search(t) or rx.search(cd):
            return t or cd, b, click
    return None, None, None

def tap_bounds(bounds: str):
    m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if not m:
        return False
    x = (int(m.group(1)) + int(m.group(3))) // 2
    y = (int(m.group(2)) + int(m.group(4))) // 2
    adb("shell", "input", "tap", str(x), str(y))
    time.sleep(0.7)
    return True

def tap_text(pattern: str, retries=10):
    for _ in range(retries):
        xml = dump_xml("_tmp")
        label, b, _ = find(xml, pattern)
        if b and tap_bounds(b):
            LOG.append(f"tap {pattern!r} -> {label!r}")
            return True
        time.sleep(0.3)
    LOG.append(f"FAIL tap {pattern!r}")
    return False

def texts(path: Path):
    return [n[0] for n in nodes(path) if n[0]]

def record(name: str, note: str = ""):
    xml = dump_xml(name)
    snap = OUT / f"{name}.txt"
    snap.write_text("\n".join(texts(xml)), encoding="utf-8")
    LOG.append(f"record {name}: {note} ({len(texts(xml))} texts)")
    return xml

def back():
    adb("shell", "input", "keyevent", "4")
    time.sleep(0.5)

def font(scale: str):
    adb("shell", "settings", "put", "system", "font_scale", scale)
    time.sleep(2)

def main():
    adb("shell", "svc", "power", "stayon", "usb")
    adb("shell", "input", "keyevent", "224")
    adb("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2)

    # Close blocking dialogs if any
    for _ in range(3):
        xml = dump_xml("_boot")
        if any("Настройки приложения" in t for t in texts(xml)):
            tap_text("Закрыть")
            break
        if any("Выберите оформление" in t for t in texts(xml)):
            tap_text("Продолжить|Готово|Bambu")
            break
        break

    font("1.15")
    record("fold_sw599_font115_settings_closed", "after boot")

    for tab in ["Модель", "Подготовка", "Нарезка", "Предпросмотр", "Печать"]:
        tap_text(tab)
        record(f"fold_tab_{tab}_font115", tab)

    # Settings gear / app settings - look for gear or long-press printer row
    tap_text("Настройки|⚙|шестерн")
    if not tap_text("Настройки приложения"):
        tap_text("Bambu Lab H2C|Принтер")
    tap_text("Настройки приложения|⚙")
    record("fold_app_settings", "settings menu")

    # Update check - find button text in settings
    for pat in ["Обновлен", "Проверить обнов", "Версия"]:
        if tap_text(pat):
            time.sleep(2)
            record("fold_update_dialog", "update")
            break

    back()
    tap_text("Закрыть")

    # Printer picker
    tap_text("Bambu Lab H2C|H2C|Принтер")
    record("fold_printer_picker", "printer list")
    tap_text("Найти по Wi")

    # Connect dialog via print tab or status
    tap_text("Печать")
    for pat in ["Подключить по Wi", "Данные подключения", "Подключить"]:
        if tap_text(pat):
            break
    record("fold_wifi_connect", "connect dialog")
    tap_text("Найти по Wi")
    time.sleep(3)
    record("fold_wifi_discover_empty_or_list", "discover result")
    # dismiss discover progress / empty dialog
    tap_text("Искать снова|Закрыть|Отмена")
    back()

    # Camera without full connect
    tap_text("Печать")
    tap_text("Камера")
    record("fold_camera_gate", "camera")
    tap_text("Подключить по Wi|Закрыть")

    # Font 1.0
    font("1.0")
    tap_text("Модель")
    record("fold_model_font10", "font 1.0")
    tap_text("Печать")
    record("fold_print_font10", "font 1.0 print")

    # Font 1.35 (~1.3+)
    font("1.35")
    tap_text("Модель")
    record("fold_model_font135", "font 1.35")
    tap_text("Печать")
    record("fold_print_font135", "font 1.35 print")

    # Restore user font
    font("1.15")

    # Cover display: request folded state (may need physical fold)
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(3)
    record("fold_cover_attempt", "after folded cmd")

    (OUT / "run_log.txt").write_text("\n".join(LOG), encoding="utf-8")
    print("\n".join(LOG))

if __name__ == "__main__":
    main()