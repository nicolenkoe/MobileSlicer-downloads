#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
V="${1:?Usage: qa/export-source.sh versionCode}"
qa/assert-release.sh "$V"
grep -Eq "^- v0\.$V([[:space:]]|$)" qa/CHANGELOG.md || { echo "Add the release to qa/CHANGELOG.md before exporting"; exit 1; }
DEST="$PWD/exports/source-v$V"
mkdir -p "$DEST"/{engine,qa,licenses,tools}
cp -a src res assets AndroidManifest.xml AGENTS.md DESIGN_NOTES.md "$DEST/"
cp -a qa/tests qa/RELEASE_POLICY.md qa/UNIVERSAL_QA_AGENT.md qa/LESSONS.md qa/ROADMAP.md qa/EXPORT_POLICY.md qa/CHANGELOG.md qa/check-release.sh qa/assert-release.sh qa/export-source.sh "$DEST/qa/"
mkdir -p "$DEST/qa/research"; [[ ! -f qa/research/CAMERA_AND_CLOUD.md ]] || cp qa/research/CAMERA_AND_CLOUD.md "$DEST/qa/research/"
mkdir -p "$DEST/qa/results/v$V"
cp qa/results/v"$V"/{review.md,apk.sha256,check.log} "$DEST/qa/results/v$V/"
# Historical test sources invoked by the regression runner.
while read -r path; do if [[ -f "$path" ]]; then mkdir -p "$DEST/$(dirname "$path")"; cp "$path" "$DEST/$path"; fi; done < <(grep -E '^build/v[0-9]+/test/.*\.java$' qa/check-release.sh)
cp -a engine/OrcaMicro/native "$DEST/engine/"
cp -a engine/OrcaMicro/LICENSE "$DEST/licenses/OrcaMicro-LICENSE.txt"
cp -a exports/source-v72/licenses/. "$DEST/licenses/"
git -C engine/OrcaSlicer diff > "$DEST/engine/orcaslicer-build-diff.patch"
git -C engine/OrcaSlicer rev-parse HEAD > "$DEST/engine/orcaslicer-commit.txt"
for f in prepare_profiles.py prepare_extra_profiles.py prepare_community_profiles.py; do [[ ! -f exports/source-v72/engine/$f ]] || cp exports/source-v72/engine/$f "$DEST/engine/"; done
cp -a engine/camera/fetch.sh engine/camera/SHA256SUMS "$DEST/engine/"
if [[ -d assets/locale ]]; then mkdir -p "$DEST/engine/locale"; cp engine/locale/build_dictionary.py engine/locale/overrides.tsv "$DEST/engine/locale/"; fi
mkdir -p "$DEST/engine/camera"; cp -a engine/camera/artifacts engine/camera/fetch.sh engine/camera/SHA256SUMS "$DEST/engine/camera/"
# Necessary runtime native library + dependencies, exact copies from selected build.
mkdir -p "$DEST/engine/prebuilt/arm64-v8a"; cp -a build/v"$V"/native/lib/arm64-v8a/*.so "$DEST/engine/prebuilt/arm64-v8a/"
(cd "$DEST/engine/prebuilt/arm64-v8a"; sha256sum *.so)> "$DEST/engine/native-sha256.txt"
cp -a build/v"$V"/legal/META-INF "$DEST/licenses/"
cp ecj.jar conscrypt-android.jar paho.jar json-test.jar "$DEST/tools/"
# Legacy packaging resource directories are not secrets, signing key is intentionally excluded.
for d in v13/legal v15/paho-res v17/legal; do mkdir -p "$DEST/build/$d"; cp -a "build/$d/." "$DEST/build/$d/"; done
mkdir -p "$DEST/build/v$V/legal"; cp -a build/v"$V"/legal/. "$DEST/build/v$V/legal/"
# Build script uses externally supplied key; never embeds key or credentials.
python - "$V" "$DEST" <<'PY'
import sys,pathlib
v,out=sys.argv[1:]
s=pathlib.Path(f'build-v{v}.sh').read_text()
s=s.replace('B="$PWD/sdk/build-tools/android-15"','B="${BUILD_TOOLS:?Set BUILD_TOOLS to Android SDK build-tools path}"').replace('A="$PWD/sdk/platforms/android-35/android.jar"','A="${ANDROID_JAR:?Set ANDROID_JAR to Android SDK platform 35 android.jar}"')
s=s.replace('$PWD/engine/color-prebuilt/arm64-v8a','$PWD/engine/prebuilt/arm64-v8a').replace('$PWD/engine/fixed-prebuilt/arm64-v8a','$PWD/engine/prebuilt/arm64-v8a')
s=s.replace('ecj.jar','tools/ecj.jar').replace('conscrypt-android.jar','tools/conscrypt-android.jar').replace('paho.jar','tools/paho.jar')
s=s.replace('cp build/v17/native/lib/arm64-v8a/libconscrypt_jni.so build/v'+v+'/native/lib/arm64-v8a/','')
s=s.replace('out=/workspace/shared/downloads/MobileSlicer-v0.'+v+'.apk','mkdir -p output\nout=output/MobileSlicer-v0.'+v+'.apk')
s=s.replace('--ks alpha.keystore --ks-pass pass:android --key-pass pass:android','--ks "${KEYSTORE:?Set your own signing keystore}" --ks-key-alias "${KEY_ALIAS:?Set key alias}" --ks-pass env:KS_PASS --key-pass env:KEY_PASS')
s=s.replace('C="$PWD/engine/camera"','''C="$PWD/engine/camera"
mkdir -p "$C/jars" "$C/res"
for f in "$C"/artifacts/*.aar; do n=$(basename "$f" .aar); unzip -p "$f" classes.jar > "$C/jars/$n.jar"; if unzip -l "$f" | grep -q ' res/'; then mkdir -p "$C/res/$n"; unzip -oq "$f" 'res/*' -d "$C/res/$n"; fi; done
cp "$C"/artifacts/*.jar "$C/jars/"''')
pathlib.Path(out,'build-apk.sh').write_text(s)
PY
chmod +x "$DEST/build-apk.sh"
cat > "$DEST/README.md" <<EOF2
# Слайсер 3D · v0.$V — архив исходников
Исходники Java, Android manifest, ресурсы, профили, Native bridge OrcaMicro, патч к точному upstream OrcaSlicer, prebuilt ARM64 библиотеки для быстрого воспроизводимого APK, зависимости Media3, тесты и независимый отчёт.
- OrcaMicro upstream e80bdacb9ea945dcf6f156bf678f077d6ac92a50, https://github.com/whoxllm/OrcaMicro
- OrcaSlicer upstream commit в engine/orcaslicer-commit.txt, https://github.com/OrcaSlicer/OrcaSlicer. Применить engine/orcaslicer-build-diff.patch ровно один раз к этому commit. NDK r27c, CMake, Ninja; upstream native/scripts содержит сборку. Для воспроизведения с предсобранными .so используйте build-apk.sh.
- Установите Android SDK 35, build-tools, Java; задайте BUILD_TOOLS, ANDROID_JAR, KEYSTORE, KEY_ALIAS, KS_PASS, KEY_PASS в защищённой среде, выполните bash build-apk.sh. APK в output/. Установочный ключ НЕ включён; другой ключ не сможет обновить уже установленный APK с прежней подписью.
- Ключи/пароли/токены/LAN-коды, личные проекты и QA-ключи не включены. Архив не предназначен для публикации секретов. Соблюдать AGPL и лицензии зависимостей, см. licenses. Native ARM64 runtime не подтверждён эмулятором x86; см. отчёт QA. 
- Перед релизом прочитайте AGENTS.md и qa/RELEASE_POLICY.md. SHA опубликованного APK в qa/results/v$V/apk.sha256.
EOF2
# This release was built before the locale dictionary was generated.
if [[ "$V" == 99 ]]; then rm -rf "$DEST/assets/locale"; fi
(cd "$DEST"; find src res assets engine/native -type f -print0 | sort -z | xargs -0 sha256sum)> "$DEST/source-sha256.txt"
printf 'v0.%s\n' "$V" > "$DEST/VERSION.txt"
apk="/workspace/shared/downloads/MobileSlicer-v0.$V.apk"
printf 'version=v0.%s\nplatform=Android\nfile=%s\nsize=%s\nsha256=%s\n' "$V" "$(basename "$apk")" "$(stat -c %s "$apk")" "$(sha256sum "$apk" | cut -d ' ' -f 1)" > "$DEST/RELEASE_MANIFEST.txt"
out="/workspace/shared/downloads/MobileSlicer-source-v0.$V.zip"
(cd "$DEST"; zip -q -r "$out" .)
unzip -tq "$out"
ls -lh "$out"
md5sum "$out"
