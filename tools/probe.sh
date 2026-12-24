#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
root=$PWD
private=$(realpath -m "${PROBE_PRIVATE:-$HOME/ran-private}")
ue="$private/UE427"
project=$root/RanProbe.uproject
fail(){ echo "$*" >&2; exit 1; }
case "$private/" in "$root/"*) fail 'Private area must be outside the repository';; esac
[[ "$private" != / && "$private" != "$HOME" ]] || fail 'Choose a dedicated private folder'
stage=${1:-check}
case $stage in
  check|source|toolchain|setup|compile|package|verify) ;;
  *) fail 'Use check, source, toolchain, setup, compile, package or verify';;
esac
if [[ $stage == verify ]]; then
  apk=${2:?Pass an absolute APK path}
  : "${ANDROID_HOME:?}"
  bt="${BUILD_TOOLS:-$ANDROID_HOME/build-tools/30.0.3}"
  "$bt/apksigner" verify --min-sdk-version 24 "$apk"
  info=$("$bt/aapt" dump badging "$apk")
  grep -Fq "package: name='org.avinashverse.ranprobe' " <<<"$info" || fail 'Unexpected package'
  grep -Fqx "native-code: 'armeabi-v7a'" <<<"$info" || fail 'Unexpected ABI'
  grep -Fqx "sdkVersion:'24'" <<<"$info" || fail 'Unexpected minimum SDK'
  grep -Fqx "targetSdkVersion:'30'" <<<"$info" || fail 'Unexpected target SDK'
  grep -q '^launchable-activity:' <<<"$info" || fail 'Missing launcher'
  if grep -q 'android.permission.INTERNET' <<<"$info"; then fail 'Unexpected network permission'; fi
  grep -E '^uses-permission' <<<"$info" || true
  unzip -Z1 "$apk" | grep -Fx 'lib/armeabi-v7a/libUE4.so' >/dev/null || fail 'Missing UE4 runtime'
  sha256sum "$apk"
  stat -c '%s bytes' "$apk"
  exit
fi
[[ $(uname -sm) == 'Linux x86_64' ]] || fail 'Expected Linux x86_64'
if [[ ! -e $private ]]; then mkdir -p "$private"; fi
[[ -O "$private" ]] || fail 'Private directory must belong to current user'
[[ $(stat -c %a "$private") == 700 ]] || fail "Use a dedicated private directory with mode 700"
free_bytes=$(df -B1 --output=avail "$private" | tail -1)
echo "Logical CPUs $(nproc), private storage $free_bytes bytes free"
free -h
df -h "$root" "$private"
if [[ $stage == check ]]; then
  (( free_bytes >= 100000000000 )) || fail 'STOP: below Epic 100 GB Linux build guidance'
  [[ $(id -u) != 0 ]] || fail 'UE4 must run unprivileged'
  echo 'Storage screen passed only. Check remaining allowance and engine access separately.'
  exit
fi
if [[ $stage == source ]]; then
  [[ ! -e $ue ]] || fail 'UE427 already present. No files overwritten.'
  (( free_bytes >= 100000000000 )) || fail 'Insufficient initial free storage'
  archive="$private/4.27.2-release.zip"
  [[ -f $archive ]] || fail 'Missing private official GitHub source archive'
  python3 - "$archive" <<'PY'
import json, sys, zipfile, pathlib
with zipfile.ZipFile(sys.argv[1]) as z:
    for i in z.infolist():
        p = pathlib.PurePosixPath(i.filename)
        if p.parts[:1] != ('UnrealEngine-4.27.2-release',) or '..' in p.parts or (i.external_attr >> 28)==10:
            sys.exit("Unsafe or unexpected archive entry")
    v=json.loads(z.read('UnrealEngine-4.27.2-release/Engine/Build/Build.version').decode('utf-8-sig'))
    if [v[k] for k in ('MajorVersion','MinorVersion','PatchVersion')] != [4,27,2]:
        sys.exit("Wrong version")
PY
  temp=$(mktemp -d "$private/unpack.XXXXXXXX")
  unzip -q "$archive" -d "$temp"
  mv -T "$temp/UnrealEngine-4.27.2-release" "$ue"
  rmdir "$temp"
  echo 'Private archive extracted. Check version and toolchain next.'
  exit
fi
[[ -f $ue/Engine/Build/Build.version ]] || fail 'Missing private engine'
python3 - "$ue/Engine/Build/Build.version" <<'PY'
import json,sys
v=json.load(open(sys.argv[1],encoding='utf-8-sig'))
if [v[k] for k in ('MajorVersion','MinorVersion','PatchVersion')] != [4,27,2]:
    sys.exit("Expected official 4.27.2")
PY
: "${ANDROID_HOME:?}" "${NDKROOT:?}" "${JAVA_HOME:?}"
export ANDROID_SDK_ROOT="$ANDROID_HOME" ANDROID_NDK_ROOT="$NDKROOT"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$PATH"
[[ -f $ANDROID_HOME/platforms/android-30/android.jar && -x $ANDROID_HOME/build-tools/30.0.3/aapt ]] || fail 'Need API 30 and build-tools 30.0.3 for this experiment'
grep -Eq '^Pkg.Revision *= *21\.(1|3)\.' "$NDKROOT/source.properties" || fail 'Check release NDK requirement'
[[ -x $JAVA_HOME/bin/javac ]] && javac -version 2>&1 | grep -q '1.8\.' || fail 'Expected JDK 8'
[[ $(id -u) != 0 ]] || fail 'Do not build as root'
echo 'UE version and basic toolchain checks passed'
[[ $stage != toolchain ]] || exit 0
: "${LIMIT_MINUTES:?Set a per-stage time limit after checking quota}"
[[ $LIMIT_MINUTES =~ ^[1-9][0-9]{0,2}$ ]] || fail 'Invalid minutes'
(( free_bytes >= 15000000000 )) || fail 'Under 15 GB free. Stop and assess.'
cd "$ue"
case $stage in
  setup)
    (( free_bytes >= 90000000000 )) || fail 'Insufficient setup headroom'
    timeout -k 60 "${LIMIT_MINUTES}m" bash Setup.sh -exclude=Mac -exclude=IOS -exclude=TVOS ;;
  compile)
    timeout -k 60 "${LIMIT_MINUTES}m" bash -ec '
      bash GenerateProjectFiles.sh -project="$1" -game -engine
      for target in UnrealHeaderTool ShaderCompileWorker UnrealPak UE4Editor RanProbeEditor; do
        args=()
        if [[ $target == RanProbeEditor ]]; then args+=("-project=$1"); fi
        bash Engine/Build/BatchFiles/Linux/Build.sh "$target" Linux Development "${args[@]}" -MaxParallelActions=6
      done' _ "$project" ;;
  package)
    out=$(mktemp -d "$private/package.XXXXXXXX")
    echo "Private output: $out"
    timeout -k 60 "${LIMIT_MINUTES}m" bash Engine/Build/BatchFiles/RunUAT.sh BuildCookRun \
      -project="$project" -noP4 -unattended -build -cook -map=/Engine/Maps/Entry \
      -platform=Android -cookflavor=ETC2 -clientconfig=Development -stage -pak -package \
      -archive -archivedirectory="$out" -AdditionalCookerOptions="-nullrhi -nosound"
    mapfile -t apks < <(find "$out" -type f -name '*.apk')
    [[ ${#apks[@]} == 1 ]] || fail 'Expected one APK'
    bash "$root/tools/probe.sh" verify "${apks[0]}" ;;
esac
