#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p artifacts jars
get(){ g=$1; a=$2; v=$3; t=$4; base=https://repo.maven.apache.org/maven2; [[ "$g" == androidx.* ]] && base=https://dl.google.com/dl/android/maven2
 path="${g//.//}/$a/$v/$a-$v.$t"; file="artifacts/$a-$v.$t"
 [[ -s "$file" ]] || curl -fsSL --retry 2 --max-time 45 "$base/$path" -o "$file"
 if [[ $t == aar ]]; then unzip -p "$file" classes.jar > "jars/$a-$v.jar"; else cp "$file" "jars/$a-$v.jar"; fi
}
for a in media3-exoplayer-rtsp media3-exoplayer media3-common media3-container media3-datasource media3-decoder media3-extractor media3-database; do get androidx.media3 "$a" 1.5.1 aar & done
get androidx.core core 1.8.0 aar &
get androidx.exifinterface exifinterface 1.3.6 aar &
get androidx.annotation annotation-jvm 1.6.0 jar &
get androidx.annotation annotation-experimental 1.3.1 aar &
get androidx.collection collection 1.2.0 jar &
get androidx.concurrent concurrent-futures 1.0.0 jar &
get androidx.lifecycle lifecycle-runtime 2.3.1 aar &
get androidx.lifecycle lifecycle-common 2.3.1 jar &
get androidx.arch.core core-common 2.1.0 jar &
get androidx.arch.core core-runtime 2.1.0 aar &
get androidx.versionedparcelable versionedparcelable 1.1.1 aar &
get com.google.guava guava 33.3.1-android jar &
get com.google.guava failureaccess 1.0.2 jar &
get org.jetbrains.kotlin kotlin-stdlib 1.8.0 jar &
get org.jetbrains.kotlin kotlin-stdlib-common 1.8.0 jar &
get org.jetbrains annotations 13.0 jar &
wait
sha256sum artifacts/* > SHA256SUMS
