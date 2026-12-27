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
# Same 324-line camera, seed and meshes. Toggle only static material shading.
for variant in reference light;do
 echo "BENCH $variant"
 adb shell am force-stop game.dhara
 adb logcat -c
 ref=false
 if [ "$variant" = reference ];then ref=true;fi
 adb shell am start -W -n game.dhara/.Main --ez profile true --ez reference "$ref"
 for step in {1..60};do
  if adb logcat -d -s Dhara | grep FRAME_OK;then break;fi
  sleep 1
 done
 adb shell input tap 756 418
 for step in {1..60};do
  if adb logcat -d -s Dhara | grep 'PAGE 2';then break;fi
  sleep 1
 done
 adb logcat -d -s Dhara | grep 'PAGE 2'
 sleep 6
 adb logcat -d -s Dhara >out/$variant-warm.txt
 adb logcat -c
 adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
 sleep 17
 adb shell dumpsys SurfaceFlinger --timestats -dump | grep -Ei "SurfaceView|averageFPS|totalFrames|droppedFrames" | head -40 || true
 adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
 adb logcat -d -s Dhara >out/$variant.txt
 adb shell dumpsys meminfo game.dhara | grep TOTAL || true
 adb exec-out screencap -p >out/$variant.png
 out/venv/bin/python pixels.py out/$variant.png
 python3 - "$variant" <<'REPORT'
import sys,statistics
for suffix in ['-warm','']:
 data=[l.split('PERF ')[1].split() for l in open('out/'+sys.argv[1]+suffix+'.txt') if 'PERF ' in l]
 print(sys.argv[1],suffix or 'steady',len(data),'frames')
 if not suffix:assert len(data)>2
 if not data:continue
 for i,title in enumerate(('delta_us','sim_us','stream_us','stage_us','render_call_us','main_cpu_us','renderables','assets'),1):
  vals=sorted(int(row[i]) for row in data)
  print(title,'median/p95/max',statistics.median(vals),vals[int(len(vals)*.95)],vals[-1])
REPORT
done
adb shell am force-stop game.dhara
for i in 1 2;do
 adb logcat -c
 timeout 45 adb shell am start -W -n game.dhara/.Main
 for j in {1..35};do if adb logcat -d -s Filament AndroidRuntime | grep -E "reason:|FATAL EXCEPTION"; then exit 1;fi; adb logcat -d -s Dhara | grep FRAME_OK && break;sleep 2;done
 adb logcat -d -s Dhara | grep FRAME_OK
 adb exec-out screencap -p >out/frame.png
 out/venv/bin/python pixels.py out/frame.png
 adb shell input keyevent HOME
 sleep 2
done
adb logcat -c
adb shell am start -W -n game.dhara/.Main
await_event(){
 for j in {1..60};do
  if adb logcat -d -s Filament AndroidRuntime | grep -E "reason:|FATAL EXCEPTION";then exit 1;fi
  if adb logcat -d -s Dhara | grep "$1";then return;fi
  sleep 1
 done
 exit 1
}
await_event FRAME_OK
adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null || true
adb shell input tap 756 418
await_event 'PAGE 2'
sleep 2
adb exec-out screencap -p >out/match.png
out/venv/bin/python pixels.py out/match.png
adb shell dumpsys meminfo game.dhara | grep 'TOTAL' || true
adb shell dumpsys SurfaceFlinger --list | grep SurfaceView | head -1 >out/layer.txt || true
layer=$(tr -d '\r' <out/layer.txt)
if [ -n "$layer" ];then
 adb shell "dumpsys SurfaceFlinger --latency '$layer'" >out/times.txt || true
 python3 - <<'PYMETRIC'
times=sorted(set(int(t[1]) for line in open('out/times.txt') if len(t:=line.split())==3 and t[1].isdigit() and 0<int(t[1])<2**63-1))
if len(times)>2:print('EMU layer presents',len(times),'rate',(len(times)-1)*1e9/(times[-1]-times[0]))
PYMETRIC
fi
adb shell input tap 821 165
await_event 'EQUIPPED 3'
adb shell screenrecord --size 640x360 --bit-rate 1000000 --time-limit 10 /sdcard/traverse.mp4 >out/record.log 2>&1 &
capture=$!
adb shell input swipe 105 401 105 298 2300
adb shell input swipe 572 214 649 224 480
adb shell input tap 879 352
await_event MOVE_OK
await_event LOOK_UP
await_event ATTACK_UP
adb shell dumpsys SurfaceFlinger --timestats -dump | grep -Ei "SurfaceView|averageFPS|totalFrames|droppedFrames" | head -40 || true
adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null || true
wait "$capture" || cat out/record.log
adb pull /sdcard/traverse.mp4 out/traverse.mp4 || true
adb exec-out screencap -p >out/after.png
out/venv/bin/python pixels.py out/after.png
adb shell input tap 56 62
await_event 'PAGE 4'
adb shell input tap 498 233
adb shell input tap 907 41
await_event 'PAGE 3'
adb logcat -c
adb shell input tap 480 210
await_event 'MATCH_LOAD round=2 alive=80 time=0.0 hp=100.0 item=0 kills=0'
await_event 'PAGE 2'
adb exec-out screencap -p >out/reset.png
out/venv/bin/python pixels.py out/reset.png
