# -*- coding: utf-8 -*-
"""Extract camera/skip/farm methods from v0.126 APK dexdump. Handle UTF-16 Windows dumps."""
import os, subprocess, zipfile
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
qa = root / "qa" / "results" / "v126"
tmp = Path(os.environ["TEMP"]) / "msqa126"
tmp.mkdir(parents=True, exist_ok=True)
apk = tmp / "MobileSlicer-v0.126.apk"
if not apk.exists():
    import shutil
    shutil.copy2(root / "output" / "MobileSlicer-v0.126.apk", apk)
dex = tmp / "classes.dex"
with zipfile.ZipFile(apk) as z:
    dex.write_bytes(z.read("classes.dex"))
    en = z.read("assets/locale/en.json")
    (qa / "apk-en.json").write_bytes(en)

sdk = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\build-tools"))
cands = sorted(sdk.glob("*/dexdump.exe"), reverse=True)
dexdump = cands[0]
print("DEXDUMP", dexdump, flush=True)
r = subprocess.run([str(dexdump), "-d", str(dex)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
raw = r.stdout
(tmp / "dexdump-raw.bin").write_bytes(raw)
if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
    text = raw.decode("utf-16")
    enc = "utf-16-bom"
elif raw[1:2] == b"\x00" and raw[3:4] == b"\x00":
    text = raw.decode("utf-16-le", "replace")
    enc = "utf-16-le"
else:
    text = raw.decode("utf-8", "replace")
    enc = "utf-8"
print("DECODE", enc, "chars", len(text), "rc", r.returncode, flush=True)
(qa / "dexdump-decode.txt").write_text(f"encoding={enc}\nbytes={len(raw)}\nchars={len(text)}\n", encoding="utf-8")

needles = [
    "expandCamera",
    "collapseCamera",
    "restoreCameraOrientation",
    "attachCameraStage",
    "restoreCameraStage",
    "showCameraPanel",
    "openCamera",
    "openSkipObjects",
    "showSkipPicker",
    "refreshFarm",
    "showFarmBoard",
    "showCloudPanel",
    "setRequestedOrientation",
    "SENSOR_LANDSCAPE",
    "setCover",
]
present = {n: (n in text) for n in needles}
print("PRESENT", present, flush=True)
(qa / "dex-methods-present.txt").write_text(
    "encoding=" + enc + "\n" + "\n".join(f"{k}={v}" for k, v in present.items()) + "\n",
    encoding="utf-8",
)

wanted = {
    "expandCamera",
    "collapseCamera",
    "restoreCameraOrientation",
    "attachCameraStage",
    "restoreCameraStage",
    "showCameraPanel",
    "openSkipObjects",
    "showSkipPicker",
    "refreshFarm",
    "showCloudPanel",
    "setCover",
    "fitContent",
}
keep = []
capture = False
current = ""
for line in text.splitlines():
    if "name          :" in line:
        name = line.split(":", 1)[-1].strip().strip("'")
        capture = name in wanted
        current = name
        if capture:
            keep.append("")
            keep.append("===== METHOD " + name + " =====")
            keep.append(line)
        continue
    if capture:
        if line.strip().startswith("Class descriptor"):
            capture = False
            continue
        keep.append(line)

(qa / "dex126-methods.txt").write_text("\n".join(keep), encoding="utf-8")

# invoke summary
summary = []
cur = None
block = []
blocks = []
for line in keep:
    if line.startswith("===== METHOD "):
        if cur:
            blocks.append((cur, block))
        cur = line.replace("===== METHOD ", "").replace(" =====", "")
        block = [line]
    elif cur:
        block.append(line)
if cur:
    blocks.append((cur, block))

for name, block in blocks:
    invokes = [ln.strip() for ln in block if "invoke-" in ln]
    consts = [ln.strip() for ln in block if "const" in ln.lower() or "sget" in ln]
    summary.append(f"## {name} invokes={len(invokes)}")
    for ln in invokes:
        summary.append("  " + ln)
    summary.append("  -- consts/sget --")
    for ln in consts[:40]:
        summary.append("  " + ln)
    summary.append("")

# global orientation evidence
ori_lines = [ln for ln in text.splitlines() if "setRequestedOrientation" in ln or "SENSOR_LANDSCAPE" in ln or "SCREEN_ORIENTATION" in ln]
summary.append("## orientation mentions in full dump: " + str(len(ori_lines)))
summary.extend(ori_lines[:50])

(qa / "code-gates.md").write_text(
    "# Code-visible gates · v0.126 APK dexdump\n\n"
    "Живой полный экран камеры этим дампом **не** доказан. Code-visible ≠ UI PASS.\n\n"
    f"dexdump encoding: `{enc}`\n\n"
    + "\n".join(f"- `{k}`: {'да' if v else 'нет'}" for k, v in present.items())
    + "\n\n## Invokes\n\n```\n"
    + "\n".join(summary)
    + "\n```\n",
    encoding="utf-8",
)
print("WROTE code-gates", flush=True)
