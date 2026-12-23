#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
version="${1:?Usage: qa/check-release.sh 48}"
apk="/workspace/shared/downloads/MobileSlicer-v0.$version.apk"
classes="build/v$version/classes"
buildtools="$PWD/sdk/build-tools/android-15"
test -f "$apk"; test -d "$classes"
out="qa/results/v$version"; mkdir -p "$out"
exec > >(tee "$out/check.log") 2>&1
date -u
sha256sum "$apk" | tee "$out/apk.sha256"
"$buildtools/apksigner" verify --verbose --print-certs "$apk"
"$buildtools/aapt" dump badging "$apk" > "$out/badging.txt"
grep -q "versionCode='$version'" "$out/badging.txt"
grep -q "versionName='0.$version'" "$out/badging.txt"
unzip -tq "$apk"
cp="$classes:json-test.jar:paho.jar:conscrypt-android.jar:sdk/platforms/android-35/android.jar"
tests=(
build/v5/test/JobTest.java
build/v7/test/MeshTest.java
build/v14/test/VersionTest.java
build/v16/test/MaterialTest.java
build/v19/test/SettingsTest.java
build/v23/test/AdhesionTest.java
build/v24/test/TrackballTest.java
build/v25/test/PreviewTest.java
build/v26/test/UpdateSourceTest.java
build/v30/test/ReadinessTest.java
build/v31/test/HiddenHmsTest.java
build/v32/test/AmsTest.java
build/v33/test/AmsDetailsTest.java
build/v34/test/AmsEditorTest.java
build/v35/test/DryerTest.java
build/v40/test/ModelTest.java
qa/tests/SafetyRegressionTest.java
qa/tests/PrinterDiscoveryTest.java
qa/tests/ModelSceneTest.java
qa/tests/SceneToolsTest.java
qa/tests/ArrangeGroupsTest.java
qa/tests/SceneImportTest.java
qa/tests/MeshAppearanceTest.java
qa/tests/MeshHitTest.java
qa/tests/DisplayUnitsTest.java
qa/tests/PlateDistributionTest.java
qa/tests/SettingRulesTest.java
qa/tests/ProjectArchiveTest.java
qa/tests/DryRuleBookTest.java
qa/tests/OfflineProfilesTest.java
qa/tests/PlaneCutTest.java
qa/tests/JobPlateTest.java
qa/tests/ImportFormatTest.java
qa/tests/Colored3mfTest.java
qa/tests/PrintProfileCheckTest.java
qa/tests/PrintControlTest.java
qa/tests/CameraCapabilityTest.java
qa/tests/CameraEndpointTest.java
qa/tests/PrinterFilesTest.java
qa/tests/PrinterReprintTest.java
qa/tests/CameraFailureTest.java
qa/tests/CameraRtspTunnelTest.java
qa/tests/ColorSlicePlanTest.java
qa/tests/ColorResultCheckTest.java
qa/tests/UiLanguageTest.java
qa/tests/UpdateFallbackTest.java
)
fail=0
for f in "${tests[@]}"; do
  name=$(basename "$f" .java)
  mkdir -p "$out/$name"
  echo "=== $name ==="
  if java -jar ecj.jar -nowarn -proc:none -source 8 -target 8 -classpath "$cp" -d "$out/$name" "$f" && java -cp "$out/$name:$cp" "ru.mobile.slicer.$name"; then echo "PASS $name"; else echo "FAIL $name"; fail=1; fi
done
adb_bin="$(command -v adb || true)"
[[ -n "$adb_bin" ]] || adb_bin="$PWD/qa/android/sdk/platform-tools/adb"
if [[ -x "$adb_bin" ]] && [[ "$(timeout 5 "$adb_bin" shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]]; then
 echo 'ANDROID runtime booted: separate visual QA required; check native ABI.'
else
 echo 'BLOCKED: Android runtime not yet booted; compiling and JVM tests are NOT UI/physical tests'
fi
echo "JVM result: $fail"
exit "$fail"
