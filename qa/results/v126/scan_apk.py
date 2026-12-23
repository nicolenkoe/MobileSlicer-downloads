# -*- coding: utf-8 -*-
"""Independent APK identity + dex string scan for v0.126. Does not modify product source."""
import hashlib, os, shutil, subprocess, zipfile
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
qa = root / "qa" / "results" / "v126"
qa.mkdir(parents=True, exist_ok=True)
apk = root / "output" / "MobileSlicer-v0.126.apk"
tmp = Path(os.environ["TEMP"]) / "msqa126"
tmp.mkdir(parents=True, exist_ok=True)
apk_copy = tmp / "MobileSlicer-v0.126.apk"
shutil.copy2(apk, apk_copy)

aapt = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools"))
# pick newest aapt
candidates = sorted(aapt.glob("*/aapt.exe"), reverse=True)
if not candidates:
    candidates = sorted(aapt.glob("*/aapt2.exe"), reverse=True)
aapt_exe = candidates[0] if candidates else None

apksigner_candidates = sorted(aapt.glob("*/apksigner.bat"), reverse=True)
apksigner = apksigner_candidates[0] if apksigner_candidates else None

java_home = r"C:\Program Files\Android\Android Studio\jbr"
env = os.environ.copy()
env["JAVA_HOME"] = java_home
env["PATH"] = java_home + r"\bin;" + env.get("PATH", "")

lines = []

def rec(s):
    print(s, flush=True)
    lines.append(s)

data = apk.read_bytes()
rec(f"FILE size={apk.stat().st_size}")
rec(f"SHA256 {hashlib.sha256(data).hexdigest().upper()}")
rec(f"MD5 {hashlib.md5(data).hexdigest().upper()}")
rec(f"TEMP_COPY {apk_copy}")

if aapt_exe:
    rec(f"AAPT {aapt_exe}")
    r = subprocess.run([str(aapt_exe), "dump", "badging", str(apk_copy)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    rec(r.stdout)
    (qa / "aapt_badging.txt").write_text(r.stdout, encoding="utf-8")
else:
    rec("AAPT MISSING")

if apksigner:
    rec(f"APKSIGNER {apksigner}")
    r = subprocess.run([str(apksigner), "verify", "--verbose", "--print-certs", str(apk_copy)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", env=env)
    rec(r.stdout)
    (qa / "apksigner.txt").write_text(r.stdout, encoding="utf-8")
else:
    rec("APKSIGNER MISSING")

# strings scan of classes.dex (UTF-8 / latin-1 safe)
needles = [
    "SENSOR_LANDSCAPE",
    "setRequestedOrientation",
    "expandCamera",
    "collapseCamera",
    "restoreCameraOrientation",
    "openSkipObjects",
    "showSkipPicker",
    "Пропустить объект",
    "Skip object",
    "Refresh farm",
    "refreshFarm",
    "openFarm",
    "Internet and cloud",
    "openCloud",
    "showCloud",
    "CameraStage",
    "setCover",
    "SCREEN_ORIENTATION",
    "cameraSavedOrientation",
    "attachCameraStage",
    "showCameraPanel",
]
found = {n: 0 for n in needles}
with zipfile.ZipFile(apk) as z:
    names = z.namelist()
    rec("ZIP_HAS classes.dex=" + str("classes.dex" in names))
    rec("ZIP_ASSETS " + ",".join([n for n in names if n.startswith("assets/locale/")]))
    dex = z.read("classes.dex")
    (tmp / "classes.dex").write_bytes(dex)
    rec(f"DEX_SIZE {len(dex)} sha256={hashlib.sha256(dex).hexdigest().upper()}")
    # also scan locale assets
    locale_blobs = []
    for n in names:
        if n.startswith("assets/locale/") or n.endswith(".json"):
            try:
                locale_blobs.append((n, z.read(n)))
            except Exception:
                pass
    haystacks = [("classes.dex", dex)] + locale_blobs
    scan_out = []
    for label, blob in haystacks:
        for n in needles:
            c = blob.count(n.encode("utf-8"))
            if c:
                found[n] += c
                scan_out.append(f"{label}: {n} x{c}")
        # UTF-16LE scan for method names in case
        for n in ["SENSOR_LANDSCAPE", "setRequestedOrientation", "expandCamera", "openSkipObjects", "showSkipPicker"]:
            c16 = blob.count(n.encode("utf-16le"))
            if c16:
                scan_out.append(f"{label}: UTF16LE {n} x{c16}")
                found[n] += c16
    rec("STRING_HITS:")
    for n, c in found.items():
        rec(f"  {n}: {c}")
    (qa / "dex-strings.txt").write_text("\n".join(scan_out) + "\n\nTOTALS\n" + "\n".join(f"{k}={v}" for k, v in found.items()) + "\n", encoding="utf-8")

    # compare dex with build/v126
    build_dex = root / "build" / "v126" / "dex" / "classes.dex"
    if build_dex.exists():
        b = build_dex.read_bytes()
        rec(f"BUILD_DEX match={b==dex} size={len(b)}")

(qa / "identity.txt").write_text("\n".join(lines), encoding="utf-8")
print("DONE identity", flush=True)
