#!/usr/bin/env bash
set -euo pipefail
umask 077
[[ $(id -u) != 0 && $PWD == "$HOME" && -z ${BUILDKITE_AGENT_ACCESS_TOKEN:-} ]]
if [[ ${1:-install} == verify ]]; then
  mapfile -t files < <(find "$PROBE_PRIVATE" -path '*/package.*/*.apk' -type f)
  [[ ${#files[@]} == 1 ]]
  apk=${files[0]}
  bash game/tools/probe.sh verify "$apk"
  bt="$ANDROID_HOME/build-tools/30.0.3"
  "$bt/zipalign" -c 4 "$apk"
  "$bt/aapt" dump permissions "$apk" > permissions.txt
  if grep -q 'uses-permission' permissions.txt; then exit 1; fi
  unzip -Z1 "$apk" > entries.txt
  grep -Eq '^assets/.*(\.obb(\.png)?|\.pak)$' entries.txt
  if grep -Ei '(^|/)(UE4Editor|UnrealPak|UnrealBuildTool|Source/)|\.(jks|keystore|p12|cpp|h|cs|log|pdb|zip)$' entries.txt; then exit 1; fi
  install -m 600 "$apk" RanProbe-armv7.apk
  exit
fi
mkdir -p "$ANDROID_HOME/cmdline-tools" "$HOME/.android"
touch "$HOME/.android/repositories.cfg"
curl -q -fsS --proto '=https' --max-time 300 https://dl.google.com/android/repository/commandlinetools-linux-9123335_latest.zip -o cli.zip
echo '0bebf59339eaa534f4217f8aa0972d14dc49e7207be225511073c661ae01da0a  cli.zip' | sha256sum -c -
unzip -q cli.zip
mv cmdline-tools "$ANDROID_HOME/cmdline-tools/8.0"
# Run only after the owner explicitly accepts Google's SDK terms for these packages.
# Use a finite input file, never accept unrelated licenses via --licenses.
printf 'y\ny\ny\ny\ny\n' > sdk-answers
JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64 "$ANDROID_HOME/cmdline-tools/8.0/bin/sdkmanager" \
  --sdk_root="$ANDROID_HOME" 'platform-tools' 'platforms;android-30' 'build-tools;30.0.3' \
  'ndk;21.3.6528147' 'cmake;3.10.2.4988404' < sdk-answers
grep -q '21.3.6528147' "$NDKROOT/source.properties"
# Provision only the transient Android debug identity, never a distribution key.
"$JAVA_HOME/bin/keytool" -genkeypair -alias androiddebugkey -dname 'CN=Android Debug,O=Android,C=US' \
  -keyalg RSA -validity 30 -keystore "$HOME/.android/debug.keystore" -storepass android -keypass android
