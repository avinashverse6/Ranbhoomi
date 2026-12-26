#!/bin/bash
set -eu
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
export ANDROID_USER_HOME="$HOME/.android" ANDROID_AVD_HOME="$HOME/.android/avd" ANDROID_EMULATOR_HOME="$HOME/.android"
mkdir -p "$ANDROID_AVD_HOME"
image='system-images;android-30;default;x86_64'
timeout 240 sdkmanager "$image" emulator >/dev/null
echo no | timeout 45 avdmanager create avd -n dhara -k "$image"
if [ ! -f "$ANDROID_AVD_HOME/dhara.ini" ]; then
 file=$(find "$HOME" -type f -name dhara.ini -print -quit); cp "$file" "$ANDROID_AVD_HOME/dhara.ini"
fi
"$ANDROID_HOME/emulator/emulator" -list-avds | grep dhara
sudo chown "$(id -u)" /dev/kvm
"$ANDROID_HOME/emulator/emulator" -avd dhara -no-window -gpu swangle -no-audio -no-snapshot -no-boot-anim -cores 2 >out/boot.log 2>&1 &
trap 'tail -35 out/boot.log; timeout 10 adb logcat -d -s Dhara AndroidRuntime Filament DEBUG | tail -140; timeout 10 adb emu kill' EXIT
adb start-server
for i in {1..50}; do if adb devices | grep -q emulator;then break;fi; sleep 1;done
timeout 45 adb wait-for-device
for i in {1..100};do [ "$(timeout 5 adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break;sleep 2;done
timeout 10 adb shell input keyevent 82
timeout 90 adb install out/x86_64.apk
for i in 1 2;do
 adb logcat -c
 timeout 45 adb shell am start -W -n game.dhara/.Main
 for j in {1..35};do if adb logcat -d -s Filament AndroidRuntime | grep -E "reason:|FATAL EXCEPTION"; then exit 1;fi; adb logcat -d -s Dhara | grep FRAME_OK && break;sleep 2;done
 adb logcat -d -s Dhara | grep FRAME_OK
 adb shell input keyevent HOME
 sleep 2
done
