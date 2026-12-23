#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
B="${BUILD_TOOLS:?Set BUILD_TOOLS to Android SDK build-tools path}"
A="${ANDROID_JAR:?Set ANDROID_JAR to Android SDK platform 35 android.jar}"
N="$PWD/engine/prebuilt/arm64-v8a"
test -s "$N/liborcamicro_engine.so"
test -s "$N/libpython3.12.so"
mkdir -p build/v126/{classes,dex,native/lib/arm64-v8a,legal}
sed 's/android:versionCode="23" android:versionName="0.23"/android:versionCode="126" android:versionName="0.126"/' AndroidManifest.xml > build/v126/AndroidManifest.xml
C="$PWD/engine/camera"
mkdir -p "$C/jars" "$C/res"
for f in "$C"/artifacts/*.aar; do n=$(basename "$f" .aar); unzip -p "$f" classes.jar > "$C/jars/$n.jar"; if unzip -l "$f" | grep -q ' res/'; then mkdir -p "$C/res/$n"; unzip -oq "$f" 'res/*' -d "$C/res/$n"; fi; done
cp "$C"/artifacts/*.jar "$C/jars/"
JARS=("$C"/jars/*.jar)
CP=$(IFS=:; echo "${JARS[*]}")
mkdir -p build/v126/generated build/v126/camerares
"$B/aapt2" compile --dir res -o build/v126/res.zip
RES=()
for d in "$C"/res/*; do [ -d "$d/res" ] || continue; z="build/v126/camerares/$(basename "$d").zip"; "$B/aapt2" compile --dir "$d/res" -o "$z"; RES+=(-R "$z"); done
PKGS=$(for f in "$C"/artifacts/*.aar; do unzip -p "$f" AndroidManifest.xml | grep -o 'package="[^"]*"' | head -1 | cut -d '"' -f2; done | paste -sd: -)
"$B/aapt2" link -I "$A" --manifest build/v126/AndroidManifest.xml -o build/v126/base.apk "${RES[@]}" -R build/v126/res.zip -A assets --auto-add-overlay --java build/v126/generated --extra-packages "$PKGS"
java -jar tools/ecj.jar -nowarn -proc:none -source 8 -target 8 -classpath "$A:tools/conscrypt-android.jar:tools/paho.jar:$CP" -d build/v126/classes $(find src build/v126/generated -name '*.java')
find build/v126/classes -name '*.class' | sort > build/v126/d8-classes.list
"$B/d8" --min-api 26 --lib "$A" --output build/v126/dex --class-list build/v126/d8-classes.list tools/conscrypt-android.jar tools/paho.jar "${JARS[@]}"
cp "$N"/*.so build/v126/native/lib/arm64-v8a/

(cd build/v126/dex; zip -q ../base.apk classes*.dex)
(cd build/v126/native; zip -q -r ../base.apk lib)
(cd build/v13/legal; zip -q -r ../../v126/base.apk META-INF)
(cd build/v15/paho-res; zip -q -r ../../v126/base.apk org META-INF about.html bundle.properties)
(cd build/v17/legal; zip -q -r ../../v126/base.apk META-INF)
if [ -d build/v115/legal ]; then cp -a build/v115/legal/. build/v126/legal/; fi
if [ -d build/v126/legal/META-INF ]; then (cd build/v126/legal; zip -q -r ../base.apk META-INF); fi
"$B/zipalign" -p -f 4 build/v126/base.apk build/v126/aligned.apk
mkdir -p output
out=output/MobileSlicer-v0.126.apk
"$B/apksigner" sign --ks "${KEYSTORE:?Set your own signing keystore}" --ks-key-alias "${KEY_ALIAS:?Set key alias}" --ks-pass env:KS_PASS --key-pass env:KEY_PASS --out "$out" build/v126/aligned.apk
"$B/apksigner" verify --verbose "$out"
"$B/aapt" dump badging "$out" | head -1
