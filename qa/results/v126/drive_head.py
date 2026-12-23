# -*- coding: utf-8 -*-
import urllib.request, ssl, pathlib
out = pathlib.Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\drive_head.txt")
urls = [
    "https://drive.google.com/uc?export=download&confirm=t&id=1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF",
    "https://drive.usercontent.google.com/download?id=1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF&export=download&confirm=t",
]
ctx = ssl.create_default_context()
chunks = []
for url in urls:
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"Range": "bytes=0-0", "User-Agent": "Mozilla/5.0 MobileSlicer-QA/0.126"},
    )
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=45) as r:
            headers = f"URL {url}\nSTATUS {r.status} {r.reason}\n{r.headers}\nBODY_LEN={len(r.read(16))}\n"
            chunks.append(headers)
            print(headers)
            disp = r.headers.get("Content-Disposition", "")
            if "apk" in disp.lower() or r.status in (200, 206) and "text/html" not in (r.headers.get("Content-Type") or ""):
                break
    except Exception as e:
        chunks.append(f"URL {url}\nERROR {e!r}\n")
        print("ERROR", url, e)
out.write_text("\n----\n".join(chunks), encoding="utf-8")
