# -*- coding: utf-8 -*-
from io import StringIO
from pathlib import Path

dump = Path(r"C:\Users\Админ\AppData\Local\Temp\msqa125\dexdump-d.txt")
out = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v125")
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
raw = dump.read_bytes()
print("DUMP_PREFIX", raw[:8])
if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
    text = raw.decode("utf-16")
elif len(raw) > 4 and raw[1] == 0:
    text = raw.decode("utf-16-le", errors="replace")
else:
    text = raw.decode("utf-8", errors="replace")
print("TEXT_LEN", len(text), "HAS_refreshFarm", "refreshFarm" in text)

present = {n: False for n in needles}
blocks = {n: [] for n in needles}
cur = None
for line in StringIO(text):
    if "name          :" in line:
        name = line.split(":", 1)[-1].strip().strip("'")
        if name in needles:
            present[name] = True
            cur = name
            blocks[name].append("===== METHOD " + name + " =====")
            blocks[name].append(line.rstrip())
        else:
            cur = None
        continue
    if line.startswith("  Class descriptor"):
        cur = None
        continue
    if cur:
        blocks[cur].append(line.rstrip())

print("PRESENT", present)
keep = []
summary = []
for n in needles:
    keep.extend(blocks[n])
    keep.append("")
    invokes = [ln.strip() for ln in blocks[n] if "invoke-" in ln]
    strings = [ln.strip() for ln in blocks[n] if "const-string" in ln]
    summary.append(
        f"## {n} present={present[n]} invokes={len(invokes)} strings={len(strings)}"
    )
    for ln in strings:
        summary.append("  STR " + ln)
    for ln in invokes:
        summary.append("  INV " + ln)
    summary.append("")

(out / "dex125-farm-cloud.txt").write_text("\n".join(keep), encoding="utf-8")
(out / "dex-methods-present.txt").write_text(
    "\n".join(f"{k}={v}" for k, v in present.items()), encoding="utf-8"
)
rf = "\n".join(blocks["refreshFarm"]).lower()
danger = [
    w
    for w in ["printcontrol", "startprint", "sendprint", "pause", "stopprint", "heat"]
    if w in rf
]
md = [
    "# Code-visible gates · v0.125 APK dex",
    "",
    "Источник: независимый `dexdump -d` `classes.dex` из APK SHA-256 `3F38BCEAE324B3C6B8A84601366B3A6A78BF53345147BE52EEEE1E08D90F7898`.",
    "",
    "Методы в dex:",
    "",
]
for k, v in present.items():
    md.append(f"- `{k}`: {'есть' if v else 'нет'}")
md += ["", "## Вызовы и строки", "", "```"]
md.extend(summary)
md += ["```", "", "## refreshFarm опасные маркеры", ""]
md.append("Найдены: " + (", ".join(danger) if danger else "нет"))
md.append(
    "PrinterStatus.read: "
    + ("да" if "printerstatus" in rf and "read" in rf else "нет")
)
(out / "code-gates.md").write_text("\n".join(md), encoding="utf-8")
print("WROTE extracts")
print("refreshFarm invoke count", sum(1 for ln in blocks["refreshFarm"] if "invoke-" in ln))
for ln in [ln.strip() for ln in blocks["refreshFarm"] if "invoke-" in ln or "const-string" in ln]:
    print(ln)
print("--- openBambuHandy ---")
for ln in [ln.strip() for ln in blocks["openBambuHandy"] if "invoke-" in ln or "const-string" in ln]:
    print(ln)
print("--- showCloudPanel strings ---")
for ln in [ln.strip() for ln in blocks["showCloudPanel"] if "const-string" in ln]:
    print(ln)
print("--- showFarmBoard strings ---")
for ln in [ln.strip() for ln in blocks["showFarmBoard"] if "const-string" in ln]:
    print(ln)
