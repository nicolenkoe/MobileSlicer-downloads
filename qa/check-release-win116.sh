#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
export PATH="$JAVA_HOME/bin:$ROOT/tools/win-shims:$PATH"
APK="$ROOT/output/MobileSlicer-v0.116.apk"
OUT="$ROOT/qa/results/v116"
mkdir -p "$OUT"
B="$ROOT/tools/win-build-tools"
SDK_BT="/c/Users/Админ/AppData/Local/Android/Sdk/build-tools/36.0.0"
AJAR="/c/Users/Админ/AppData/Local/Android/Sdk/platforms/android-37.0/android.jar"
TMP="/c/Temp/ms-v116.apk"
cp -f "$APK" "$TMP"
echo "=== SHA ==="
sha256sum "$APK" | tee "$OUT/apk.sha256.check"
echo "=== apksigner ==="
java -jar "$SDK_BT/lib/apksigner.jar" verify --verbose --print-certs "$TMP" | tee "$OUT/apksigner-verify.txt"
echo "=== badging ==="
"$B/aapt" dump badging "$TMP" | tee "$OUT/badging.txt" | head -3
grep -q "versionCode='116'" "$OUT/badging.txt"
grep -q "versionName='0.116'" "$OUT/badging.txt"
echo BADGING_OK
unzip -tq "$TMP"
# classpath
JARS=()
for j in tools/json-test.jar tools/paho.jar tools/conscrypt-android.jar; do
  [[ -f "$j" ]] && JARS+=("$j")
done
# find jars
ls tools/*.jar >/dev/null 2>&1 || true
CP="build/v116/classes"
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
  mkdir -p "$OUT/$name"
  echo "=== $name ==="
  if java -jar tools/ecj.jar -nowarn -proc:none -source 8 -target 8 -classpath "$CP" -d "$OUT/$name" "$f" \
    && java -cp "$OUT/$name:$CP" "ru.mobile.slicer.$name"; then
    echo "PASS $name"
  else
    echo "FAIL $name"
    fail=1
  fi
done
echo "JVM_PARTIAL_FAIL=$fail"
exit "$fail"
