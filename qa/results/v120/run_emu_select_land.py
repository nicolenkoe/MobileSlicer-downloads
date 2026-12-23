# -*- coding: utf-8 -*-
import json, os, re, subprocess, time
from pathlib import Path

adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
s = "emulator-5554"
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v120\emu")
results = {}

def sh(*a, bin=False, timeout=40):
    r = subprocess.run([adb, "-s", s, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return r.stdout if bin else r.stdout.decode("utf-8", "replace")

def dump():
    sh("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    return sh("shell", "cat", "/sdcard/ui.xml")

def labels(xml):
    ts = [m.group(1) for m in re.finditer(r'text="([^"]*)"', xml) if m.group(1)]
    ds = [m.group(1) for m in re.finditer(r'content-desc="([^"]*)"', xml) if m.group(1)]
    return ts + ds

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
        items.append({"text": attr("text"), "desc": attr("content-desc"), "pkg": attr("package"),
                      "x1": int(b.group(1)), "y1": int(b.group(2)), "x2": int(b.group(3)), "y2": int(b.group(4))})
    return items

def save(name, xml=None):
    if xml is None:
        xml = dump()
    (out / f"{name}.xml").write_text(xml, encoding="utf-8")
    (out / f"{name}.txt").write_text("\n".join(labels(xml)), encoding="utf-8")
    png = sh("exec-out", "screencap", "-p", bin=True)
    if isinstance(png, bytes) and png.startswith(b"\x89PNG"):
        (out / f"{name}.png").write_bytes(png)
    print("SAVE", name, labels(xml)[:12], flush=True)
    return xml

def tap_any(xml, needles, pkg="ru.mobile.slicer"):
    for needle in needles:
        for n in nodes(xml):
            if pkg and n["pkg"] != pkg:
                continue
            blob = (n["text"] or "") + " " + (n["desc"] or "")
            if needle.lower() in blob.lower():
                x = (n["x1"] + n["x2"]) // 2
                y = (n["y1"] + n["y2"]) // 2
                sh("shell", "input", "tap", str(x), str(y))
                print("TAP", needle, "@", x, y, flush=True)
                return True
    print("MISS", needles, flush=True)
    return False

def launch():
    sh("shell", "am", "force-stop", "ru.mobile.slicer")
    time.sleep(0.3)
    sh("shell", "am", "start", "-n", "ru.mobile.slicer/.MainActivity")
    time.sleep(2.0)

sh("shell", "wm", "user-rotation", "lock", "0")
sh("shell", "wm", "size", "reset")
sh("shell", "wm", "density", "reset")
sh("shell", "settings", "put", "system", "font_scale", "1.0")
launch()
xml = dump()
tap_any(xml, ("Модель",),)
time.sleep(0.8)
xml = dump()
save("s00_model", xml)
tap_any(xml, ("Копии",))
time.sleep(0.8)
xml = dump()
save("s01_copies", xml)
# tap increase quantity via content-desc or the first ▴
if not tap_any(xml, ("Увеличить Количество",)):
    # fallback: first up triangle
    ups = [n for n in nodes(xml) if n["pkg"]=="ru.mobile.slicer" and (n["text"]=="▴" or "Увеличить Количество" in (n["desc"] or ""))]
    if ups:
        n = ups[0]
        sh("shell", "input", "tap", str((n["x1"]+n["x2"])//2), str((n["y1"]+n["y2"])//2))
        print("TAP up fallback", flush=True)
time.sleep(0.5)
xml = dump()
save("s02_count2", xml)
results["count_labels"] = labels(xml)
tap_any(xml, ("Сохранить копии и разместить на столе",))
time.sleep(1.3)
xml = dump()
save("s03_placed", xml)
results["placed"] = labels(xml)
# open object menu / chooser
tap_any(xml, ("Меню объекта", "⋮"))
time.sleep(0.7)
xml = dump()
save("s04_menu", xml)
results["menu"] = labels(xml)
if "Все" not in labels(xml) and "Выбрать объекты" not in " ".join(labels(xml)):
    # tap object chip / filename area
    tap_any(xml, ("Объект", "cube20"))
    time.sleep(0.6)
    xml = dump()
    save("s05_obj", xml)
# long press model? try Ещё then look
if "Все" not in labels(xml):
    tap_any(xml, ("Ещё",))
    time.sleep(0.6)
    xml = dump()
    save("s06_more", xml)
    results["more"] = labels(xml)
results["all_visible"] = "Все" in labels(xml)
if results["all_visible"]:
    tap_any(xml, ("Все",))
    time.sleep(0.6)
    xml = dump()
    save("s07_all", xml)
    results["after_all"] = labels(xml)

# landscape camera with scroll
sh("shell", "settings", "put", "system", "accelerometer_rotation", "0")
sh("shell", "wm", "user-rotation", "lock", "1")
time.sleep(0.8)
launch()
xml = dump()
tap_any(xml, ("Печать",))
time.sleep(0.9)
xml = dump()
save("s10_land_print", xml)
if "Камера" not in labels(xml):
    sh("shell", "input", "swipe", "1200", "800", "1200", "300", "300")
    time.sleep(0.6)
    xml = dump()
    save("s11_land_scrolled", xml)
results["land_print_after_scroll"] = labels(xml)
opened = tap_any(xml, ("Камера",))
time.sleep(1.1)
xml = dump()
save("s12_land_camera", xml)
results["land_camera"] = labels(xml)
cj = " | ".join(labels(xml))
results["land_camera_opened"] = opened and ("Камера" in cj)
results["land_watch"] = ("Смотреть видео" in cj) or ("Watch video" in cj)
results["land_wifi"] = "Подключить по Wi" in cj and "Камера ·" in cj
tap_any(xml, ("Закрыть",))

sh("shell", "wm", "user-rotation", "lock", "0")
sh("shell", "settings", "put", "system", "accelerometer_rotation", "1")
launch()
save("s99_final")
(out / "select_land_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: results[k] for k in results if k not in ("count_labels","placed","menu","more","after_all","land_print_after_scroll","land_camera")}, ensure_ascii=False), flush=True)
