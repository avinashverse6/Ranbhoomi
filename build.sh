set -eu
sdk="$ANDROID_HOME/platforms/android-35/android.jar"
export PATH="$ANDROID_HOME/build-tools/35.0.0:$PATH"
mkdir -p out/bin out/dex
javac --release 11 -cp "$sdk" -d out/bin src/game/dhara/*.java
jar cf out/app.jar -C out/bin .
d8 --min-api 26 --lib "$sdk" --output out/dex out/app.jar
python3 foley.py
out/venv/bin/python launcher.py
aapt package -S out/launcher -0 wav -f -M AndroidManifest.xml -I "$sdk" -A out/mobile -F out/raw.apk
zip -jq out/raw.apk out/dex/*.dex
tool="$ANDROID_HOME/ndk/27.2.12479018/toolchains/llvm/prebuilt/linux-x86_64/bin"
for pair in armeabi-v7a:armv7a-linux-androideabi arm64-v8a:aarch64-linux-android x86_64:x86_64-linux-android;do
 abi=${pair%:*}
 mkdir -p "out/lib/$abi"
 "$tool/${pair#*:}26-clang" -O2 -shared -fPIC -Wl,-z,max-page-size=16384 -Wl,--no-undefined timing.c -o "out/lib/$abi/libtiming.so" -lEGL
 (cd out && zip -q raw.apk "lib/$abi/libtiming.so")
done
zipalign -f 4 out/raw.apk out/aligned.apk
keytool -genkeypair -keystore out/local.jks -storepass android -keypass android -keyalg RSA -alias qa -dname CN=LocalTest -validity 365 >/dev/null 2>&1
apksigner sign --ks out/local.jks --ks-pass pass:android --out out/Dhara.apk out/aligned.apk
apksigner verify out/Dhara.apk
python3 verify.py
(cd out && sha256sum Dhara.apk | tee Dhara.sha256)
