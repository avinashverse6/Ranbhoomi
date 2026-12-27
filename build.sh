set -eu
sdk="$ANDROID_HOME/platforms/android-35/android.jar"
export PATH="$ANDROID_HOME/build-tools/35.0.0:$PATH"
mkdir -p out/bin out/dex
javac --release 11 -cp "$sdk" -d out/bin src/game/dhara/*.java
jar cf out/app.jar -C out/bin .
d8 --min-api 26 --lib "$sdk" --output out/dex out/app.jar
aapt package -f -M AndroidManifest.xml -I "$sdk" -A out/mobile -F out/raw.apk
zip -jq out/raw.apk out/dex/*.dex
zipalign -f 4 out/raw.apk out/aligned.apk
keytool -genkeypair -keystore out/local.jks -storepass android -keypass android -keyalg RSA -alias qa -dname CN=LocalTest -validity 365 >/dev/null 2>&1
apksigner sign --ks out/local.jks --ks-pass pass:android --out out/Dhara.apk out/aligned.apk
apksigner verify out/Dhara.apk
python3 verify.py
(cd out && sha256sum Dhara.apk | tee Dhara.sha256)
