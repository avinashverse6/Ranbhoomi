#!/usr/bin/env bash
set -euo pipefail
: "${ANDROID_HOME:?Set ANDROID_HOME}" "${JAVA_HOME:?Set JAVA_HOME}"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/build-tools/36.1.0:$PATH"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export XDG_CONFIG_HOME="$tmp/config"
mkdir -p "$XDG_CONFIG_HOME/godot" build
keytool -genkeypair -keystore "$tmp/debug.keystore" -storepass android -keypass android -alias androiddebugkey -dname 'CN=Android Debug,O=Android,C=US' -keyalg RSA -validity 3650
cat >"$XDG_CONFIG_HOME/godot/editor_settings-4.8.tres" <<SETTINGS
[gd_resource type="EditorSettings" format=3]
[resource]
export/android/java_sdk_path = "$JAVA_HOME"
export/android/android_sdk_path = "$ANDROID_HOME"
export/android/debug_keystore = "$tmp/debug.keystore"
SETTINGS
godot --headless --import
godot --headless --quit-after 12
timeout 45 godot --headless --script tests/smoke.gd 2>&1 | tee "$tmp/test"
grep -q '^PASS' "$tmp/test"
if grep -q "ERROR:" "$tmp/test"; then exit 1; fi
timeout 45 godot --headless --fixed-fps 60 --script tests/match.gd
timeout 20 godot --headless --fixed-fps 60 --script tests/armory.gd
for arch in armv7 arm64 universal; do
  apk="build/$arch.apk"
  godot --headless --export-release "$arch" "$tmp/$arch.apk"
  zipalign -P 16 -f 4 "$tmp/$arch.apk" "$tmp/aligned.apk"
  apksigner sign --ks "$tmp/debug.keystore" --ks-pass pass:android --out "$apk" "$tmp/aligned.apk"
  apksigner verify --verbose "$apk"
  aapt dump badging "$apk" >"$tmp/info"
  grep -E '^(package:|sdkVersion|targetSdkVersion|native-code|uses-permission|launchable-activity)' "$tmp/info"
  grep -q "^sdkVersion:'24'" "$tmp/info"
  aapt dump xmltree "$apk" AndroidManifest.xml >"$tmp/manifest"
  grep -q android.intent.action.MAIN "$tmp/manifest"
  grep -q android.intent.category.LAUNCHER "$tmp/manifest"
  grep -q "lib/$([[ $arch == arm64 ]] && echo arm64-v8a || echo armeabi-v7a)/libgodot_android.so" <(unzip -Z1 "$apk")
  if grep -q 'android.permission.INTERNET' "$tmp/info"; then exit 1; fi
  actual=$(unzip -Z1 "$apk" | awk -F/ '/^lib\//{print $2}' | LC_ALL=C sort -u | xargs)
  case "$arch" in
    armv7) expected=armeabi-v7a ;;
    arm64) expected=arm64-v8a ;;
    universal) expected="arm64-v8a armeabi-v7a" ;;
  esac
  test "$actual" = "$expected"
  stat -c '%n %s bytes' "$apk"
  (cd build && sha256sum "$arch.apk" >"$arch.apk.sha256" && sha256sum -c "$arch.apk.sha256")
done
sha256sum build/{armv7,arm64,universal}.apk >build/SHA256SUMS
