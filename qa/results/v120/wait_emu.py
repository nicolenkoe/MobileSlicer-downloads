# -*- coding: utf-8 -*-
import os, subprocess, time
adb = os.path.expandvars(r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe")
for i in range(72):
    t = subprocess.check_output([adb, "devices"], text=True, errors="replace")
    print(i, t.replace("\n", " | "), flush=True)
    line = [ln for ln in t.splitlines() if ln.startswith("emulator-5554")]
    if line and line[0].endswith("\tdevice"):
        r = subprocess.run([adb, "-s", "emulator-5554", "shell", "getprop", "sys.boot_completed"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        boot = (r.stdout or "").strip()
        print("boot", boot, "rc", r.returncode, flush=True)
        if boot == "1":
            raise SystemExit(0)
    time.sleep(5)
raise SystemExit(1)
