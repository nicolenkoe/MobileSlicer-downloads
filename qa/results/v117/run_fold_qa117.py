#!/usr/bin/env python3
"""Independent QA v0.117 — Fold6 USB RFCX7071S8J."""
import re, subprocess, time, xml.etree.ElementTree as ET
from pathlib import Path

ADB = Path.home() / "AppData/Local/Android/Sdk/platform-tools/adb.exe"
SERIAL = "RFCX7071S8J"
OUT = Path(__file__).resolve().parent / "screens"
PKG = "ru.mobile.slicer"
LOG = Path(__file__).resolve().parent / "run_log.txt"


def log(msg):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%H:%M:%S')} {msg}\n")
    print(msg)


def adb(*args):
    return subprocess.run(
        [str(ADB), "-s", SERIAL, *args], capture_output=True, text=True, timeout=180
    )


def dismiss_lock():
    adb("shell", "input", "keyevent", "224")
    adb("shell", "wm", "dismiss-keyguard")
    adb("shell", "input", "swipe", "900", "1600", "900", "400", "200")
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
    raw = local.read_text(encoding="utf-8", errors="ignore") if local.exists() else ""
    if local.exists():
        root = ET.parse(local)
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
    log(f"dump {name} lines={len(texts)} pkg_in_xml={PKG in raw}")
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
        if tap_text(p, r"ПОНЯТНО|Понятно|ОТМЕНА|Отмена"):
            continue
        if nodes(p):
            return
    log("WARN: app nodes sparse")


def env_capture():
    r = adb("shell", "cmd", "window", "displays")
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
    log("start v117 qa")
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
        p = dump(f"tab_{tab}")
        tap_text(p, pat)
        dump(f"tab_{tab}_after")

    p = dump("before_gear")
    tap_text(p, r"^⚙$")
    dump("app_settings")
    p = dump("close_settings")
    tap_text(p, r"Закрыть")
    dump("after_settings")

    p = dump("goto_print")
    tap_text(p, r"^Печать$")
    dump("print_main")

    p = dump("wifi_btn")
    tap_text(p, r"Подключить по Wi")
    dump("wifi_connect")
    p = dump("disc1")
    if tap_text(p, r"Найти по Wi"):
        time.sleep(5)
        dump("wifi_discover")
    p = dump("close_disc")
    tap_text(p, r"Закрыть|Отмена|Искать снова")
    back()

    p = dump("cam_prep")
    tap_text(p, r"^Печать$")
    tap_text(dump("cam_tap"), r"^Камера$")
    dump("camera_dialog")
    joined = (OUT / "camera_dialog.txt").read_text(encoding="utf-8") if (OUT / "camera_dialog.txt").exists() else ""
    is_live = "Видео в реальном времени" in joined or "●" in joined
    has_play100 = "PLAY 100" in joined
    log(f"camera: live={is_live} play100={has_play100}")
    tap_text(dump("cam_close"), r"Закрыть")

    p = dump("files_prep")
    tap_text(p, r"^Печать$")
    tap_text(dump("files_tap"), r"^Файлы$")
    dump("files_gate")
    back()
    back()

    p = dump("upd_prep")
    tap_text(p, r"^v0\.117$|^v0\.116$|^v0\.11")
    time.sleep(2)
    dump("update_check")
    tap_text(dump("upd_close"), r"ОК|Закрыть|Позже|Later")

    font("1.0")
    tap_text(dump("f10_nav"), r"^Печать$")
    dump("print_font10")

    font("1.35")
    tap_text(dump("f135_nav"), r"^Печать$")
    dump("print_font135")

    for name in ("print_font10", "print_font135"):
        t = (OUT / f"{name}.txt").read_text(encoding="utf-8") if (OUT / f"{name}.txt").exists() else ""
        log(f"{name}: Состояние={'Состояние' in t}, empty={'Состояние не получено' in t}")

    font("1.15")
    adb("shell", "cmd", "device_state", "state", "folded")
    time.sleep(2.5)
    dismiss_lock()
    dump("cover_folded")
    r = adb("shell", "dumpsys", "display")
    (OUT / "display_cover.txt").write_text(r.stdout or "", encoding="utf-8")

    r_sc = adb("shell", "screencap", "-d", "0", "-p", "/sdcard/v117d0.png")
    log(f"screencap -d0 rc={r_sc.returncode} err={(r_sc.stderr or '')[:120]}")
    subprocess.run(
        [str(ADB), "-s", SERIAL, "pull", "/sdcard/v117d0.png", str(OUT / "screencap_d0.png")],
        capture_output=True,
    )
    cap = OUT / "screencap_d0.png"
    if cap.exists():
        log(f"screencap d0 bytes={cap.stat().st_size}")

    adb("shell", "cmd", "device_state", "state", "opened")
    time.sleep(2.5)
    dismiss_lock()
    ensure_app()
    dump("after_unfold")
    font("1.15")

    adb("shell", "svc", "power", "stayon", "false")
    adb("shell", "input", "keyevent", "223")
    log("done v117")


if __name__ == "__main__":
    main()