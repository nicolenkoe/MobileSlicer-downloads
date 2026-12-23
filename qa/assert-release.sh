#!/usr/bin/env bash
# Mandatory before publishing a release to Drive. Does not upload.
set -euo pipefail
cd "$(dirname "$0")/.."
v="${1:?Usage: qa/assert-release.sh VERSION_CODE}"
apk="/workspace/shared/downloads/MobileSlicer-v0.$v.apk"
dir="qa/results/v$v"
test -f "$dir/review.md" && test -f "$dir/check.log" && test -f "$dir/apk.sha256"
sha=$(sha256sum "$apk"|awk '{print $1}')
test "$(awk '{print $1}' "$dir/apk.sha256")" = "$sha"
grep -Fq "$sha" "$dir/review.md"
grep -q 'JVM result: 0' "$dir/check.log"
grep -Fq '**Вердикт: GO.**' "$dir/review.md"
if grep -Fiq 'NO-GO' "$dir/review.md"; then echo 'Release rejected by QA'; exit 1; fi
# The installed v0.54/56 production signature must remain identical.
cert="$PWD/sdk/build-tools/android-15/apksigner"
reference="/workspace/shared/downloads/MobileSlicer-v0.56.apk"
if [[ -f "$reference" ]]; then
    expected="$("$cert" verify --print-certs "$reference" | sed -n 's/^Signer #1 certificate SHA-256 digest: //p')"
    actual="$("$cert" verify --print-certs "$apk" | sed -n 's/^Signer #1 certificate SHA-256 digest: //p')"
    test -n "$expected" && test "$expected" = "$actual"
fi
echo "QA release gate passed: $sha"
