# -*- coding: utf-8 -*-
import zipfile, pathlib
apk = r"C:\Users\Админ\Documents\MobileSlicer\output\MobileSlicer-v0.121.apk"
out = pathlib.Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v121\update-notes.txt")
z = zipfile.ZipFile(apk)
names = [n for n in z.namelist() if "note" in n.lower() or n.endswith("update-notes.txt")]
print("NAMES", names)
text = ""
if "assets/update-notes.txt" in z.namelist():
    text = z.read("assets/update-notes.txt").decode("utf-8", "replace")
    out.write_text(text, encoding="utf-8")
print(text[:2500])
print("---HAS_121---", "0.121" in text or "121" in text)
print("---WATCH---", "Watch video" in text or "Смотреть видео" in text)
