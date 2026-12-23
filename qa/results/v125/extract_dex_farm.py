# -*- coding: utf-8 -*-
"""Extract farm/cloud/skip evidence from v0.125 APK dexdump."""
import subprocess
from pathlib import Path

dexdump = Path.home() / "AppData/Local/Android/Sdk/build-tools/36.0.0/dexdump.exe"
if not dexdump.exists():
    dexdump = Path(r"C:\Users\Админ\AppData\Local\Android\Sdk\build-tools\36.0.0\dexdump.exe")
dex = Path(r"C:\Users\Админ\AppData\Local\Temp\msqa125\dex\classes.dex")
out_dir = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v125")
raw = out_dir / "dex125-full-methods.txt"
print("DEXDUMP start", flush=True)
r = subprocess.run([str(dexdump), "-d", str(dex)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
text = r.stdout.decode("utf-8", "replace")
print("DEXDUMP bytes", len(text), "rc", r.returncode, flush=True)

needles = [
    "refreshFarm",
    "showFarmBoard",
    "showCloudPanel",
    "openBambuHandy",
    "farmBucket",
    "farmPrinterCard",
    "farmState",
    "openSkipObjects",
    "showSkipPicker",
]
# Keep only MainActivity method headers and following body until next method
lines = text.splitlines()
keep = []
capture = False
current = ""
wanted_prefixes = tuple(needles)
for i, line in enumerate(lines):
    if "name          :" in line or "name          :" in line.replace("'", ""):
        pass
    if "name          :" in line:
        name = line.split(":", 1)[-1].strip().strip("'")
        capture = name in needles
        current = name
        if capture:
            keep.append("")
            keep.append("===== METHOD " + name + " =====")
            keep.append(line)
        continue
    if capture:
        if line.startswith("    #") and "name          :" not in line and keep and "=====" in keep[-1]:
            pass
        # stop at next method header inside same class: a line with "name          :" handled above
        if line.strip().startswith("Class descriptor"):
            capture = False
            continue
        keep.append(line)

# Also record whether skip methods exist at all
present = {n: (n in text) for n in needles}
print("PRESENT", present, flush=True)
(out_dir / "dex-methods-present.txt").write_text(
    "\n".join(f"{k}={v}" for k, v in present.items()), encoding="utf-8"
)

# Extract invoke targets from refreshFarm / openBambuHandy / showCloudPanel / showFarmBoard
interesting = []
block = []
cur = None
for line in keep:
    if line.startswith("===== METHOD "):
        if cur and block:
            interesting.append((cur, block))
        cur = line.split()[-2] if line.endswith(" =====") else line
        cur = line.replace("===== METHOD ", "").replace(" =====", "")
        block = [line]
    elif cur:
        block.append(line)
if cur and block:
    interesting.append((cur, block))

summary = []
for name, block in interesting:
    invokes = [ln.strip() for ln in block if "invoke-" in ln]
    strings = [ln.strip() for ln in block if "const-string" in ln]
    summary.append(f"## {name} invokes={len(invokes)} strings={len(strings)}")
    for ln in strings:
        summary.append("  STR " + ln)
    for ln in invokes:
        summary.append("  INV " + ln)
    summary.append("")

(out_dir / "dex125-farm-cloud.txt").write_text("\n".join(keep), encoding="utf-8")
(out_dir / "code-gates.md").write_text(
    "# Code-visible gates · v0.125 APK dex\n\n"
    "Источник: независимый `dexdump -d` `classes.dex` из APK SHA-256 "
    "`3F38BCEAE324B3C6B8A84601366B3A6A78BF53345147BE52EEEE1E08D90F7898`.\n\n"
    "Методы в dex:\n\n"
    + "\n".join(f"- `{k}`: {'есть' if v else 'нет'}" for k, v in present.items())
    + "\n\n## Вызовы и строки\n\n```\n"
    + "\n".join(summary)
    + "\n```\n",
    encoding="utf-8",
)
print("WROTE dex125-farm-cloud.txt and code-gates.md", flush=True)
