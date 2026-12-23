# -*- coding: utf-8 -*-
"""Emulator matrix: 280/320 dp × font 1.0/1.3 — tabs + print/camera gates. Not a substitute for physical Fold cover."""
import re, subprocess, time, os
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
apk = r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.117.apk"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v117\emu")
out.mkdir(parents=True, exist_ok=True)

def devices():
    t = subprocess.check_output([adb, "devices"], text=True, errors="replace")
    return [ln.split()[0] for ln in t.splitlines() if "\tdevice" in ln]

def wait_emu(timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        for d in devices():
            if d.startswith("emulator-"):
                boot = subprocess.check_output([adb, "-s", d, "shell", "getprop", "sys.boot_completed"], text=True, errors="replace").strip()
                if boot == "1":
                    return d
        time.sleep(3)
    raise SystemExit("EMU_TIMEOUT")

def sh(s, *a):
    return subprocess.check_output([adb, "-s", s, *a], stderr=subprocess.STDOUT)

def dump(s):
    sh(s, "shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh(s, "shell", "cat", "/sdcard/ui.xml").decode("utf-8", "replace")

def texts(xml):
    return [m.group(1) for m in re.finditer(r'text="([^"]+)"', xml)]

def tap(s, xml, needle):
    for m in re.finditer(r'text="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        if needle in m.group(1):
            x = (int(m.group(2)) + int(m.group(4))) // 2
            y = (int(m.group(3)) + int(m.group(5))) // 2
            sh(s, "shell", "input", "tap", str(x), str(y))
            return True
    return False

def save(s, name, xml):
    (out / f"{name}.txt").write_text("\n".join(texts(xml)), encoding="utf-8")
    (out / f"{name}.xml").write_text(xml, encoding="utf-8")
    png = sh(s, "exec-out", "screencap", "-p")
    if png[:8] == b"\x89PNG\r\n\x1a\n":
        (out / f"{name}.png").write_bytes(png)

def set_size(s, dp_w, font):
    # density 160 → 1dp=1px; width px = dp
    sh(s, "shell", "wm", "density", "160")
    sh(s, "shell", "wm", "size", f"{dp_w}x640")
    sh(s, "shell", "settings", "put", "system", "font_scale", str(font))
    time.sleep(1)

def reset(s):
    sh(s, "shell", "wm", "size", "reset")
    sh(s, "shell", "wm", "density", "reset")
    sh(s, "shell", "settings", "put", "system", "font_scale", "1.0")

def dismiss(s, xml):
    for lab in ("ПОНЯТНО", "Понятно", "OK", "ОК", "Continue", "Продолжить"):
        if tap(s, xml, lab):
            time.sleep(0.8)
            return True
    return False

def nav_tab(s, xml, name):
    hits = []
    for m in re.finditer(rf'text="{re.escape(name)}"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        hits.append(((int(m.group(1))+int(m.group(3)))//2, (int(m.group(2))+int(m.group(4)))//2))
    if not hits:
        return False
    hits.sort(key=lambda p: p[1])
    sh(s, "shell", "input", "tap", str(hits[-1][0]), str(hits[-1][1]))
    return True

s = wait_emu()
print("EMU", s)
print(sh(s, "install", "-r", apk).decode("utf-8", "replace")[-120:])
results = []

for w in (280, 320):
    for font in (1.0, 1.3):
        tag = f"w{w}_f{str(font).replace('.', '')}"
        print("CASE", tag)
        set_size(s, w, font)
        sh(s, "shell", "am", "force-stop", "ru.mobile.slicer")
        time.sleep(0.4)
        sh(s, "shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
        time.sleep(2.5)
        xml = dump(s)
        for _ in range(3):
            if dismiss(s, xml):
                xml = dump(s)
            else:
                break
        save(s, f"{tag}_start", xml)
        ts = texts(xml)
        # theme chooser?
        if any("тем" in t.lower() or "theme" in t.lower() for t in ts):
            for lab in ("Далее", "Готово", "ОК", "OK", "Продолжить", "Выбрать"):
                if tap(s, xml, lab):
                    time.sleep(1)
                    xml = dump(s)
                    break
            save(s, f"{tag}_after_theme", xml)
            ts = texts(xml)

        ok_tabs = []
        for tab in ("Модель", "Подготовка", "Нарезка", "Просмотр", "Печать", "Model", "Prepare", "Slice", "Preview", "Print"):
            xml = dump(s)
            if nav_tab(s, xml, tab):
                time.sleep(1)
                xml = dump(s)
                save(s, f"{tag}_tab_{tab}", xml)
                ok_tabs.append(tab)
        # print camera/files gates
        xml = dump(s)
        nav_tab(s, xml, "Печать") or nav_tab(s, xml, "Print")
        time.sleep(1)
        xml = dump(s)
        save(s, f"{tag}_print", xml)
        cam = tap(s, xml, "Камера") or tap(s, xml, "Camera")
        time.sleep(1)
        xml = dump(s)
        save(s, f"{tag}_camera", xml)
        joined = " ".join(texts(xml))
        gate_cam = ("Подключить" in joined) or ("Wi" in joined) or ("Connect" in joined)
        # close
        tap(s, xml, "Закрыть") or tap(s, xml, "Close") or sh(s, "shell", "input", "keyevent", "4")
        time.sleep(0.5)
        xml = dump(s)
        files = tap(s, xml, "Файлы") or tap(s, xml, "Files")
        time.sleep(1)
        xml = dump(s)
        save(s, f"{tag}_files", xml)
        joined_f = " ".join(texts(xml))
        gate_files = ("Подключить" in joined_f) or ("Wi" in joined_f) or ("Connect" in joined_f) or ("сначала" in joined_f.lower())
        # clipping heuristic: very few texts or missing nav
        nav_ok = any(t in ok_tabs for t in ("Печать", "Print", "Модель", "Model"))
        note = {
            "tag": tag,
            "tabs": ok_tabs,
            "nav_ok": nav_ok,
            "cam_gate": gate_cam,
            "files_gate": gate_files,
            "start_n": len(ts),
            "print_sample": texts(dump(s))[:15],
        }
        results.append(note)
        print(note)

reset(s)
(out / "matrix_summary.txt").write_text("\n".join(str(r) for r in results), encoding="utf-8")
print("DONE", len(results))
