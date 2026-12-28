#!/bin/bash
set -eu
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$PATH"
export ANDROID_USER_HOME="$HOME/.android" ANDROID_AVD_HOME="$HOME/.android/avd" ANDROID_EMULATOR_HOME="$HOME/.android"
mkdir -p "$ANDROID_AVD_HOME"
image='system-images;android-30;default;x86_64'
timeout 240 sdkmanager "$image" emulator >/dev/null
sudo chown "$(id -u)" /dev/kvm
adb start-server
a(){ adb -s "emulator-$1" "${@:2}"; }
cleanup(){
 for port in 5554 5556;do
  a "$port" logcat -d -s Dhara AndroidRuntime |tail -20 || true
  a "$port" emu kill || true
 done
 wait || true
}
trap cleanup EXIT
event(){
 for i in {1..80};do
  if a "$1" logcat -d -s Dhara|grep "$2"|tail -1|grep .;then return;fi
  sleep 1
 done
 echo "Missing $2 on $1";exit 1
}
for port in 5554 5556;do
 echo no|avdmanager create avd -n "lan$port" -k "$image"
 "$ANDROID_HOME/emulator/emulator" -avd "lan$port" -port "$port" -no-window -gpu swangle -no-audio -no-snapshot -no-boot-anim -cores 2 -memory 2048 >"out/lan$port.log" 2>&1 &
 timeout 90 adb -s "emulator-$port" wait-for-device
 for j in {1..100};do if [ "$(a "$port" shell getprop sys.boot_completed|tr -d '\r')" = 1 ];then break;fi;sleep 2;done
 a "$port" shell input keyevent 82
 a "$port" shell wm size 540x960
 # Android's per-AVD virtual router forwards to Ethernet, not wlan0.
 a "$port" shell svc wifi disable
 sleep 3
 a "$port" shell ip -4 addr show eth0 | grep '10.0.2.15'
 a "$port" install out/Dhara.apk
 a "$port" shell am start -W -n game.dhara/.Main
 event "$port" FRAME_OK
done
a 5554 shell input tap 100 245
event 5554 'LOCAL_STATE joined=true'
sleep 2
a 5554 shell uiautomator dump /sdcard/room.xml >/dev/null
room=$(a 5554 shell cat /sdcard/room.xml|grep -oE 'Local room [0-9.]+:[0-9]{6}'|head -1|cut -d' ' -f3)
test -n "$room"
# Older virtual routers may assign identical private addresses.
if a 5556 shell ip -4 addr show | grep -Fq "inet ${room%:*}/";then
 a 5554 emu redir add tcp:38271:38271 | grep OK
 room=10.0.2.2:${room##*:}
 echo "Virtual router redirection"
fi
a 5556 shell input tap 100 304
sleep 2
a 5556 shell input text "$room"
a 5556 shell input keyevent ENTER
event 5556 'LOCAL_STATE joined=true peers=2'
event 5554 'LOCAL_STATE joined=true peers=2'
a 5554 shell input tap 480 312
event 5554 'LOCAL_PLAY units=80'
event 5556 'LOCAL_PLAY units=80'
a 5556 shell input swipe 114 401 154 305 2200
event 5554 REMOTE_MOVED
event 5556 MOVE_CONFIRMED
for port in 5554 5556;do a "$port" exec-out screencap -p >"out/lan$port.png";done
a 5554 logcat -c
a 5556 shell input tap 890 37
event 5556 LOCAL_LEFT
event 5554 'LOCAL_STATE joined=true peers=1'
a 5554 shell input tap 890 37
event 5554 LOCAL_LEFT
