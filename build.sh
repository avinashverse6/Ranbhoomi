#!/bin/bash
set -euo pipefail
sdk="${ANDROID_HOME}/platforms/android-35/android.jar"
export PATH="${ANDROID_HOME}/build-tools/35.0.0:$PATH"
mkdir -p out/{bin,dex} lib
for name in filament gltfio;do
 curl -fsSL --retry 2 "https://repo.maven.apache.org/maven2/com/google/android/filament/$name-android/1.56.0/$name-android-1.56.0.aar" -o out/$name.aar
done
sha256sum -c <<'SUM'
b03d35dd50698d0c61e28eec24734b7b257a0f13017817375598c0d3af49da39  out/filament.aar
25370a7b6a5af3be66367b6d609deed18b37333e1963b7ee6856f50e0dab544e  out/gltfio.aar
SUM
for n in filament gltfio;do unzip -p out/$n.aar classes.jar > out/$n.jar;done
javac --release 11 -cp "$sdk:out/*" -d out/bin src/game/dhara/*.java
jar cf out/app.jar -C out/bin .
d8 --min-api 26 --lib "$sdk" --output out/dex out/*.jar
keytool -genkeypair -keystore out/local.jks -storepass android -keypass android -keyalg RSA -alias qa -dname CN=LocalTest -validity 365 >/dev/null 2>&1
for abi in armeabi-v7a arm64-v8a x86_64;do
 mkdir -p lib/$abi
 for n in filament gltfio;do unzip -p out/$n.aar "jni/$abi/*.so" > lib/$abi/lib$n-jni.so;done
 aapt package -f -M AndroidManifest.xml -I "$sdk" -A assets -F out/raw.apk
 zip -q out/raw.apk lib/$abi/*.so
 zip -jq out/raw.apk out/dex/*.dex
 zipalign -f 4 out/raw.apk out/aligned.apk
 apksigner sign --ks out/local.jks --ks-pass pass:android --out out/$abi.apk out/aligned.apk
 apksigner verify out/$abi.apk
done
python3 verify.py
