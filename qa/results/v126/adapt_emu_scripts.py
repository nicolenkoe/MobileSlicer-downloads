# -*- coding: utf-8 -*-
"""Copy v125 emulator QA scripts and retarget them to v0.126. QA-only, not product source."""
from pathlib import Path

src_main = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v125\run_emu_qa125.py")
src_fu = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v125\run_followup125.py")
dst_main = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\run_emu_qa126.py")
dst_fu = Path(r"C:\Users\Админ\Documents\MobileSlicer\qa\results\v126\run_followup126.py")

def adapt(text, followup=False):
    text = text.replace(r"qa\results\v125\emu", r"qa\results\v126\emu")
    text = text.replace("v0.125", "v0.126")
    text = text.replace("0.125", "0.126")
    text = text.replace("versionCode=125", "versionCode=126")
    text = text.replace('"125"', '"126"')
    text = text.replace("QA125_DONE", "QA126_DONE")
    text = text.replace("FOLLOWUP125_DONE", "FOLLOWUP126_DONE")
    text = text.replace("Independent emulator QA for MobileSlicer v0.126", "Independent emulator QA for MobileSlicer v0.126")
    text = text.replace("Follow-up independent QA v0.126", "Follow-up independent QA v0.126")
    # old Drive version for "offers old" check: working channel is 0.125
    if followup:
        text = text.replace(
            'results["update_offers_old"] = (("0.124" in ublob or "0.123" in ublob) and',
            'results["update_offers_old"] = (("0.125" in ublob or "0.124" in ublob) and',
        )
        text = text.replace('and "0.126" not in ublob)', 'and "0.126" not in ublob)')
    else:
        text = text.replace(
            'results["update_offers_old"] = (("0.124" in ublob or "0.123" in ublob) and',
            'results["update_offers_old"] = (("0.125" in ublob or "0.124" in ublob) and',
        )
        text = text.replace('    and "0.126" not in ublob)', '    and "0.126" not in ublob)')
        text = text.replace(
            'results["versionName"] = "0.126" if "versionName=0.126" in installed else "MISMATCH"',
            'results["versionName"] = "0.126" if "versionName=0.126" in installed else "MISMATCH"',
        )
    return text

dst_main.write_text(adapt(src_main.read_text(encoding="utf-8"), followup=False), encoding="utf-8")
dst_fu.write_text(adapt(src_fu.read_text(encoding="utf-8"), followup=True), encoding="utf-8")
print("adapted", dst_main, dst_fu)
