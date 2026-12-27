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
"$ANDROID_HOME/emulator/emulator" -avd dhara -no-window -gpu swangle -no-audio -no-snapshot -no-boot-anim -cores 2 -memory 3072 >out/boot.log 2>&1 &
trap 'tail -35 out/boot.log; timeout 10 adb logcat -d -s Dhara AndroidRuntime Filament DEBUG | tail -140; timeout 10 adb emu kill' EXIT
adb start-server
for i in {1..50}; do if adb devices | grep -q emulator;then break;fi; sleep 1;done
timeout 45 adb wait-for-device
for i in {1..100};do [ "$(timeout 5 adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break;sleep 2;done
timeout 10 adb shell input keyevent 82
adb shell wm size 540x960
timeout 160 adb install out/x86_64.apk
for backend in filament gles;do
 adb shell am force-stop game.dhara
 adb logcat -c
 direct=false
 if [ "$backend" = gles ];then direct=true;fi
 adb shell am start -W -n game.dhara/.Main --ez lab true --ez profile true --ez direct "$direct"
 for mode in 0 1 2 3 4;do
  if [ "$mode" != 0 ];then adb shell input keyevent 62;fi
  for i in {1..55};do
   if adb logcat -d -s Dhara |grep "PASS $mode";then break;fi
   if adb logcat -d -s AndroidRuntime |grep 'FATAL EXCEPTION';then exit 1;fi
   sleep 1
  done
  adb logcat -d -s Dhara |grep "PASS $mode"
  sleep 4
  adb logcat -c
  adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
  sleep 12
  echo "MEASURE $backend $mode"
  adb shell dumpsys SurfaceFlinger --timestats -dump |grep -Ei 'SurfaceView|averageFPS|totalFrames|droppedFrames' |tee out/diag-$backend-$mode.txt
  adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
  adb logcat -d -s Dhara |grep PERF >>out/diag-$backend-$mode.txt || true
  adb exec-out screencap -p >out/diag-$backend-$mode.png
 done
done
