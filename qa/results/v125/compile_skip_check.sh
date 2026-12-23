#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL="*"
cd "$(dirname "$0")/../../.."
ROOT="$PWD"
JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
export PATH="$ROOT/tools/win-shims:$JAVA_HOME/bin:$PATH"
A="/c/Users/Админ/AppData/Local/Android/Sdk/platforms/android-37.0/android.jar"
TMP="/c/Temp/ms-skip-classes"
rm -rf "$TMP"
mkdir -p "$TMP" /c/Temp/ms-skip-test
CP="$A:$ROOT/tools/conscrypt-android.jar:$ROOT/tools/paho.jar:$ROOT/build/v125/generated"
for j in "$ROOT"/engine/camera/jars/*.jar; do CP="$CP:$j"; done
echo "=== ecj skip sources ==="
java -jar "$ROOT/tools/ecj.jar" -nowarn -proc:none -source 8 -target 8 -classpath "$CP" -d "$TMP" $(find "$ROOT/src" "$ROOT/build/v125/generated" -name '*.java')
echo ECJ_OK
test -f "$TMP/ru/mobile/slicer/MainActivity.class"
test -f "$TMP/ru/mobile/slicer/Mono3mf.class"
test -f "$TMP/ru/mobile/slicer/SliceObjects.class"
echo CLASSES_OK
java -jar "$ROOT/tools/ecj.jar" -nowarn -proc:none -source 8 -target 8 -classpath "$TMP:$ROOT/tools/json-test.jar:$A:$ROOT/tools/paho.jar" -d /c/Temp/ms-skip-test "$ROOT/qa/tests/SliceObjectsTest.java"
java -cp "/c/Temp/ms-skip-test:$TMP:$ROOT/tools/json-test.jar:$A:$ROOT/tools/paho.jar" ru.mobile.slicer.SliceObjectsTest
echo TEST_OK
