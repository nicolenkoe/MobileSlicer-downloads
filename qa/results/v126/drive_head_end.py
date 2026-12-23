# -*- coding: utf-8 -*-
import urllib.request, ssl, pathlib
out = pathlib.Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\drive_head_end.txt")
url = "https://drive.usercontent.google.com/download?id=1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF&export=download&confirm=t"
ctx = ssl.create_default_context()
req = urllib.request.Request(url, method="GET", headers={"Range": "bytes=0-0", "User-Agent": "Mozilla/5.0 MobileSlicer-QA/0.126-end"})
try:
    with urllib.request.urlopen(req, context=ctx, timeout=45) as r:
        text = f"STATUS {r.status} {r.reason}\n{r.headers}\nBODY_LEN={len(r.read(16))}\n"
        print(text)
        out.write_text(text, encoding="utf-8")
except Exception as e:
    out.write_text(repr(e), encoding="utf-8")
    print("ERROR", e)
