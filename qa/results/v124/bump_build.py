# -*- coding: utf-8 -*-
from pathlib import Path
p = Path(r"C:\Users\Админ\Documents\MobileSlicer\build-apk.sh")
t = p.read_text(encoding="utf-8")
t = t.replace("v123", "v124")
t = t.replace('versionCode="123" android:versionName="0.123"', 'versionCode="124" android:versionName="0.124"')
t = t.replace("MobileSlicer-v0.123.apk", "MobileSlicer-v0.124.apk")
p.write_text(t, encoding="utf-8")
print(t.splitlines()[8])
print(t.splitlines()[9])
print([ln for ln in t.splitlines() if "MobileSlicer-v" in ln][0])
