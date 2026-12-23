#!/usr/bin/env bash
set -euo pipefail
export MSYS_NO_PATHCONV=1
export MSYS2_ARG_CONV_EXCL="*"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
export PATH="$ROOT/tools/win-shims:/c/Users/Админ/AppData/Local/Programs/Python/Python312:$JAVA_HOME/bin:$PATH"
export ANDROID_BUILD_TOOLS="/c/Users/Админ/AppData/Local/Android/Sdk/build-tools/36.0.0"
export BUILD_TOOLS="$ROOT/tools/win-build-tools"
export ANDROID_JAR="/c/Users/Админ/AppData/Local/Android/Sdk/platforms/android-37.0/android.jar"
# Permanent local signing key — never publish signing/ to Drive source ZIP.
ENV_FILE="$ROOT/signing/local.env"
test -s "$ENV_FILE"
test -s "$ROOT/signing/mobileslicer-release.jks"
# shellcheck disable=SC1090
set -a
source "$ENV_FILE"
set +a
export KEYSTORE="$ROOT/${KEYSTORE#./}"
if [[ "$KEYSTORE" != /* && "$KEYSTORE" != [A-Za-z]:* ]]; then
  KEYSTORE="$ROOT/$KEYSTORE"
fi
export KEYSTORE KEY_ALIAS KS_PASS KEY_PASS
echo "JAVA_CMD=$(command -v java)"
echo "JAVA=$(java -version 2>&1 | head -1)"
echo "PYTHON=$(python -V)"
echo "ROOT=$ROOT"
echo "KEYSTORE=$KEYSTORE"
echo "KEY_ALIAS=$KEY_ALIAS"
test -s "$ANDROID_JAR"
test -s "$KEYSTORE"
test -x "$ANDROID_BUILD_TOOLS/aapt2.exe" || test -f "$ANDROID_BUILD_TOOLS/aapt2.exe"
cd "$ROOT"
exec bash build-apk.sh
