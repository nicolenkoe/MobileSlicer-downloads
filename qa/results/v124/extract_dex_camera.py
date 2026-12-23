# -*- coding: utf-8 -*-
"""Independent dex extract for v0.124 vs v0.123 camera methods. QA only."""
import os
import re
from pathlib import Path

tmp = Path(os.path.expandvars(r"%TEMP%\msqa124"))
qa = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v124")
qa.mkdir(parents=True, exist_ok=True)


def extract_class(path, class_desc):
    text = path.read_text(encoding="utf-8", errors="replace")
    needle = "Class descriptor  : '%s'" % class_desc
    i = text.find(needle)
    if i < 0:
        return None
    start = text.rfind("\nClass #", 0, i)
    if start < 0:
        start = i
    nxt = text.find("\nClass #", i + 10)
    if nxt < 0:
        nxt = len(text)
    return text[start:nxt]


def method_blocks(cls, name):
    pat = re.compile(
        r"    #\d+\s+: \(in L[^;]+;\)\n      name          : '%s'\n" % re.escape(name)
    )
    out = []
    for m in pat.finditer(cls):
        start = m.start()
        nxt = cls.find("\n    #", start + 8)
        if nxt < 0:
            nxt = len(cls)
        out.append(cls[start:nxt])
    return out


def grep_lines(cls, needles):
    hits = []
    for i, line in enumerate(cls.splitlines(), 1):
        if any(n in line for n in needles):
            hits.append("%d:%s" % (i, line))
    return hits


for ver in ("123", "124"):
    dump = tmp / ("dex%s.txt" % ver)
    print("LOAD", ver, dump.stat().st_size)
    cam = extract_class(dump, "Lru/mobile/slicer/CameraStage;")
    main = extract_class(dump, "Lru/mobile/slicer/MainActivity;")
    print(ver, "CameraStage", None if cam is None else len(cam), "Main", None if main is None else len(main))
    (qa / ("dex%s-CameraStage.txt" % ver)).write_text(cam or "MISSING", encoding="utf-8")
    names = [
        "showCameraPanel",
        "cameraPreviewHeight",
        "showThemePanel",
        "expandCamera",
        "restoreCameraStage",
        "restoreCameraOrientation",
        "attachCameraStage",
        "openCamera",
        "collapseCamera",
    ]
    chunks = []
    if main:
        for n in names:
            blocks = method_blocks(main, n)
            chunks.append("===== %s count=%d =====\n" % (n, len(blocks)))
            for b in blocks:
                chunks.append(b)
                chunks.append("\n")
        needles = [
            "showCameraPanel",
            "cameraPreviewHeight",
            "showThemePanel",
            "setCover",
            "SENSOR_LANDSCAPE",
            "setRequestedOrientation",
            "cameraSavedOrientation",
            "const/16",
            "dp(240)",
        ]
        chunks.append("===== MAIN GREP =====\n")
        chunks.extend(x + "\n" for x in grep_lines(main, [
            "showCameraPanel",
            "cameraPreviewHeight",
            "setCover",
            "SENSOR_LANDSCAPE",
            "setRequestedOrientation",
            "restoreCameraOrientation",
        ]))
    (qa / ("dex%s-MainActivity-camera.txt" % ver)).write_text("".join(chunks) if chunks else "MISSING", encoding="utf-8")
    if cam:
        (qa / ("dex%s-CameraStage-grep.txt" % ver)).write_text(
            "\n".join(grep_lines(cam, [
                "setCover", "fitContent", "cover", "CENTER_CROP", "FIT_CENTER",
                "onLayout", "videoW", "videoH", "const/16", "const/high16",
            ])),
            encoding="utf-8",
        )

print("DONE extract")
