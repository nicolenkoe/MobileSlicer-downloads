import zipfile, hashlib, os, sys
apk = os.path.join(os.environ["TEMP"], "MobileSlicer-v0.120.apk")
needles = [
    "Смотреть видео".encode("utf-8"),
    "Смотреть видео".encode("utf-16le"),
    "▶ Смотреть видео".encode("utf-8"),
    "Развернуть видео на весь экран".encode("utf-8"),
    "Развернуть видео на весь экран".encode("utf-16le"),
    "Закрыть полный экран".encode("utf-8"),
    "Закрыть полный экран".encode("utf-16le"),
    "Щипок или двойное касание".encode("utf-8"),
    "Подключить по Wi".encode("utf-8"),
    "CameraStage".encode("utf-8"),
    "cameraFullDialog".encode("utf-8"),
]
print("APK", apk, "size", os.path.getsize(apk))
with zipfile.ZipFile(apk) as z:
    names = z.namelist()
    print("entries", len(names), "has classes.dex", "classes.dex" in names)
    blobs = []
    for n in names:
        if n.endswith((".dex", ".xml", ".txt", ".json")) or n.startswith("assets/"):
            blobs.append((n, z.read(n)))
    for needle in needles:
        hits = [n for n,b in blobs if needle in b]
        print(("HIT" if hits else "MISS"), needle[:40], hits[:6])
