#!/bin/bash
set -eu
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
image='system-images;android-30;default;x86_64'
sdkmanager "$image" emulator >/dev/null
echo no | avdmanager create avd -n dhara -k "$image"
sudo chown "$(id -u)" /dev/kvm
"$ANDROID_HOME/emulator/emulator" -avd dhara -no-window -gpu swiftshader_indirect -no-audio -no-snapshot -no-boot-anim -cores 2 >out/boot.log 2>&1 &
trap 'tail -20 out/boot.log; adb logcat -d -s Dhara AndroidRuntime Filament | tail -55; adb emu kill' EXIT
timeout 240 adb wait-for-device
for i in {1..100};do [ "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break;sleep 2;done
adb shell input keyevent 82
adb install out/x86_64.apk
for i in 1 2;do
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main
 for j in {1..45};do adb logcat -d -s Dhara | grep FRAME_OK && break;sleep 2;done
 adb logcat -d -s Dhara | grep FRAME_OK
 adb shell input keyevent HOME
 sleep 2
done
