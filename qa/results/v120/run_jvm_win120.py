# -*- coding: utf-8 -*-
"""Partial Windows JVM regressions for v0.120. Not a substitute for qa/check-release.sh."""
import os, subprocess
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
java = r"C:\Program Files\Android\Android Studio\jbr\bin\java.exe"
ecj = root / "tools" / "ecj.jar"
ajar = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-37.0\android.jar"))
if not ajar.exists():
    ajar = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-36\android.jar"))
out = root / "qa" / "results" / "v120" / "jvm-win"
out.mkdir(parents=True, exist_ok=True)
classes = root / "build" / "v120" / "classes"
# fallback to any compiled classes
if not classes.exists():
    for cand in [root / "build" / "v119" / "classes", root / "build" / "v118" / "classes", root / "build" / "v117" / "classes"]:
        if cand.exists():
            classes = cand
            break
jars = list((root / "tools").glob("*.jar"))
cp_parts = [str(classes)] + [str(j) for j in jars] + [str(ajar)]
cp = ";".join(cp_parts)
tests = [
    "SafetyRegressionTest",
    "UpdateFallbackTest",
    "UiLanguageTest",
    "CameraFailureTest",
    "CameraCapabilityTest",
    "PrintControlTest",
    "PrinterDiscoveryTest",
    "CameraEndpointTest",
    "CameraRtspTunnelTest",
]
log = []
fail = 0
for name in tests:
    src = root / "qa" / "tests" / f"{name}.java"
    dest = out / name
    dest.mkdir(parents=True, exist_ok=True)
    line = f"=== {name} classes={classes} ==="
    print(line, flush=True)
    log.append(line)
    c1 = subprocess.run(
        [java, "-jar", str(ecj), "-nowarn", "-proc:none", "-source", "8", "-target", "8", "-classpath", cp, "-d", str(dest), str(src)],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
    )
    log.append(c1.stdout)
    if c1.returncode != 0:
        msg = f"FAIL compile {name} rc={c1.returncode}"
        print(msg, flush=True)
        log.append(msg)
        fail = 1
        continue
    run_cp = str(dest) + ";" + cp
    c2 = subprocess.run(
        [java, "-cp", run_cp, f"ru.mobile.slicer.{name}"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
    )
    log.append(c2.stdout)
    status = "PASS" if c2.returncode == 0 else "FAIL"
    if c2.returncode != 0:
        fail = 1
    msg = f"{status} {name} rc={c2.returncode}"
    print(msg, flush=True)
    print(c2.stdout[-800:], flush=True)
    log.append(msg)
(out / "jvm-win120.log").write_text("\n".join(log), encoding="utf-8")
print("JVM_PARTIAL_FAIL", fail)
raise SystemExit(fail)
