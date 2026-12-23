# -*- coding: utf-8 -*-
import hashlib, urllib.request
from pathlib import Path

out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126")
expected = "A632001F1AC1D5185225342281F2AF03415DD9301FA2510BD0BE6D1DD36C1A7F"
files = {
    "drive": "https://drive.usercontent.google.com/download?id=1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF&export=download&confirm=t",
    "github": "https://github.com/nicolenkoe/MobileSlicer-downloads/releases/latest/download/MobileSlicer.apk",
}
for name, url in files.items():
    dest = out / f"{name}-MobileSlicer-v0.126.apk"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 MobileSlicer-QA/0.126"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
        print(name, "STATUS", r.status, "LEN", len(data), "DISP", r.headers.get("Content-Disposition"))
    dest.write_bytes(data)
    sha = hashlib.sha256(data).hexdigest().upper()
    print(name, "SHA", sha, "MATCH", sha == expected)
