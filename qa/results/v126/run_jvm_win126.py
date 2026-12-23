# -*- coding: utf-8 -*-
"""Partial Windows JVM regressions for v0.126. Not a substitute for qa/check-release.sh.
json-test.jar MUST be on the classpath BEFORE android.jar.
"""
import os, subprocess
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
java = r"C:\Program Files\Android\Android Studio\jbr\bin\java.exe"
ecj = root / "tools" / "ecj.jar"
json_test = root / "tools" / "json-test.jar"
ajar = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-37.0\android.jar"))
if not ajar.exists():
    ajar = Path(os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platforms\android-35\android.jar"))
out = root / "qa" / "results" / "v126" / "jvm-win"
out.mkdir(parents=True, exist_ok=True)
classes = root / "build" / "v126" / "classes"
if not classes.exists():
    raise SystemExit("MISSING build/v126/classes")
if not json_test.exists():
    raise SystemExit("MISSING tools/json-test.jar")
other_jars = [j for j in (root / "tools").glob("*.jar") if j.name not in ("ecj.jar", "json-test.jar")]
# json-test.jar BEFORE android.jar
cp_parts = [str(classes), str(json_test)] + [str(j) for j in other_jars] + [str(ajar)]
cp = ";".join(cp_parts)
tests = [
    "PrintControlTest",
    "UiLanguageTest",
    "UpdateFallbackTest",
    "CameraFailureTest",
    "SliceObjectsTest",
    "CameraCapabilityTest",
    "PrinterDiscoveryTest",
    "SafetyRegressionTest",
]
log = [f"CP={cp}", f"json-test before android.jar: {cp.find(str(json_test)) < cp.find(str(ajar))}"]
fail = 0
for name in tests:
    src = root / "qa" / "tests" / f"{name}.java"
    if not src.exists():
        msg = f"NOT RUN {name} missing source"
        print(msg, flush=True)
        log.append(msg)
        continue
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
        print(c1.stdout[-1200:], flush=True)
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
(out / "jvm-win126.log").write_text("\n".join(log), encoding="utf-8")
print("JVM_PARTIAL_FAIL", fail)
raise SystemExit(fail)
