#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
export PATH="$JAVA_HOME/bin:$ROOT/tools/win-shims:$PATH"
APK="$ROOT/output/MobileSlicer-v0.117.apk"
OUT="$ROOT/qa/results/v117"
mkdir -p "$OUT"
B="$ROOT/tools/win-build-tools"
SDK_BT="/c/Users/Админ/AppData/Local/Android/Sdk/build-tools/36.0.0"
AJAR="/c/Users/Админ/AppData/Local/Android/Sdk/platforms/android-37.0/android.jar"
TMP="/c/Temp/ms-v117.apk"
cp -f "$APK" "$TMP"
echo "=== SHA ==="
sha256sum "$APK" | tee "$OUT/apk.sha256.check"
echo "=== apksigner ==="
java -jar "$SDK_BT/lib/apksigner.jar" verify --verbose --print-certs "$TMP" | tee "$OUT/apksigner-verify-win117.txt"
echo "=== badging ==="
"$B/aapt" dump badging "$TMP" | tee "$OUT/badging-win117.txt" | head -3
grep -q "versionCode='117'" "$OUT/badging-win117.txt"
grep -q "versionName='0.117'" "$OUT/badging-win117.txt"
echo BADGING_OK
unzip -tq "$TMP"
CP="build/v117/classes"
for j in tools/*.jar; do CP="$CP:$j"; done
CP="$CP:$AJAR"
fail=0
tests=(
  qa/tests/SafetyRegressionTest.java
  qa/tests/UpdateFallbackTest.java
  qa/tests/UiLanguageTest.java
  qa/tests/CameraFailureTest.java
  qa/tests/PrintControlTest.java
  qa/tests/PrinterDiscoveryTest.java
)
for f in "${tests[@]}"; do
  name=$(basename "$f" .java)
  mkdir -p "$OUT/jvm-win117/$name"
  echo "=== $name ==="
  if java -jar tools/ecj.jar -nowarn -proc:none -source 8 -target 8 -classpath "$CP" -d "$OUT/jvm-win117/$name" "$f" \
    && java -cp "$OUT/jvm-win117/$name:$CP" "ru.mobile.slicer.$name"; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    fail=1
  fi
done
echo "JVM_PARTIAL_FAIL=$fail"
exit "$fail"
