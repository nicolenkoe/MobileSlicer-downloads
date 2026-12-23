# -*- coding: utf-8 -*-
import hashlib, os, shutil, zipfile
from pathlib import Path

root = Path(r"C:\Users\Админ\Documents\MobileSlicer")
dest = root / "exports" / "source-v125"
zip_path = root / "output" / "MobileSlicer-source-v0.125.zip"
apk = root / "output" / "MobileSlicer-v0.125.apk"

deny_names = {
    "local.env", "mobileslicer-release.jks", "pcmon-gh-token.json",
}
deny_parts = {"signing", ".git", "__pycache__", "node_modules"}

if dest.exists():
    shutil.rmtree(dest)
dest.mkdir(parents=True)

def allowed(p: Path) -> bool:
    if p.name in deny_names:
        return False
    if any(part in deny_parts for part in p.parts):
        return False
    if p.suffix.lower() in {".jks", ".keystore", ".idsig"}:
        return False
    return True

copy_roots = [
    "src", "res", "assets", "AndroidManifest.xml", "AGENTS.md", "DESIGN_NOTES.md",
    "FARM_PLAN.md", "CLOUD_PLAN.md", "AI_WATCH_PLAN.md", "SKIP_OBJECTS.md",
    "VERSION.txt", "build-apk.sh",
    "qa/tests", "qa/RELEASE_POLICY.md", "qa/UNIVERSAL_QA_AGENT.md", "qa/LESSONS.md",
    "qa/EXPORT_POLICY.md", "qa/CHANGELOG.md", "qa/check-release.sh", "qa/assert-release.sh",
    "qa/export-source.sh", "qa/results/v125/review.md", "qa/results/v125/apk.sha256",
    "qa/results/v125/impact.md",
    "engine/prebuilt", "engine/native", "engine/camera/artifacts", "engine/camera/fetch.sh",
    "engine/camera/SHA256SUMS", "tools/ecj.jar", "tools/conscrypt-android.jar",
    "tools/paho.jar", "tools/json-test.jar", "tools/win-build.sh",
]
for rel in copy_roots:
    src = root / rel
    if not src.exists():
        continue
    target = dest / rel
    if src.is_dir():
        for dirpath, dirnames, filenames in os.walk(src):
            dirnames[:] = [d for d in dirnames if d not in deny_parts]
            for name in filenames:
                sp = Path(dirpath) / name
                if not allowed(sp):
                    continue
                tp = dest / sp.relative_to(root)
                tp.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(sp, tp)
    elif allowed(src):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)

sha = hashlib.sha256(apk.read_bytes()).hexdigest()
(dest / "RELEASE_MANIFEST.txt").write_text(
    "version=v0.125\nplatform=Android\nfile=MobileSlicer-v0.125.apk\n"
    f"size={apk.stat().st_size}\nsha256={sha}\n"
    "note=Рабочий APK v0.125. В текущих исходниках уже есть черновик пропуска объектов, его нет в этом APK.\n",
    encoding="utf-8",
)
(dest / "VERSION.txt").write_text("v0.125\n", encoding="utf-8")
(dest / "BUILD.txt").write_text(
    "Windows: Git bash tools/win-build.sh\n"
    "Нужны Android SDK, Java, свой ключ подписи вне архива.\n"
    "Секреты, ключи, LAN-коды и токены не включены.\n",
    encoding="utf-8",
)

if zip_path.exists():
    zip_path.unlink()
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for p in dest.rglob("*"):
        if p.is_file():
            z.write(p, p.relative_to(dest).as_posix())

# secret scan
bad = []
with zipfile.ZipFile(zip_path) as z:
    for n in z.namelist():
        low = n.lower()
        if any(x in low for x in ("signing/", ".jks", "local.env", "gh-token", "keystore")):
            bad.append(n)
print("ZIP", zip_path, zip_path.stat().st_size)
print("SHA256", hashlib.sha256(zip_path.read_bytes()).hexdigest())
print("MD5", hashlib.md5(zip_path.read_bytes()).hexdigest())
print("BAD", bad)
print("FILES", len(zipfile.ZipFile(zip_path).namelist()))
