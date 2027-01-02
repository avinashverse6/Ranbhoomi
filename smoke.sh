#!/bin/bash
trap 'adb logcat -d -s Dhara AndroidRuntime | tail -45' ERR
set -eu
python3 recovery_checks.py
python3 state_check.py
# Only target the disposable test emulator launched by this job.
export ANDROID_SERIAL=emulator-5554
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
boot_avd(){
"$ANDROID_HOME/emulator/emulator" -avd dhara -port 5554 -no-window -gpu swangle -no-audio -no-snapshot -no-boot-anim -cores 2 -memory 3072 >>out/boot.log 2>&1 &
avd_pid=$!
trap 'tail -35 out/boot.log; timeout 10 adb logcat -d -s Dhara AndroidRuntime Filament DEBUG | tail -140; timeout 10 adb emu kill' EXIT
adb start-server
for i in {1..50}; do if adb devices | grep -q emulator;then break;fi; sleep 1;done
timeout 45 adb wait-for-device
for i in {1..100};do [ "$(timeout 5 adb shell getprop sys.boot_completed | tr -d '\r')" = 1 ] && break;sleep 2;done
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
timeout 10 adb shell input keyevent 82
adb shell wm size 540x960

}
await_event(){
 local livepid
 livepid=$(adb shell pidof game.dhara | tr -d '\r')
 test -n "$livepid"
 for ((j=1;j<=${2:-60};j++));do
  if adb logcat -d -s Filament AndroidRuntime | grep -E "reason:|FATAL EXCEPTION";then exit 1;fi
  if adb logcat -d --pid="$livepid" -s Dhara | grep "$1";then return;fi
  sleep 1
 done
 exit 1
}
# Keep motion evidence on its own disposable boot, before paired timings.
boot_avd
sleep 15
timeout 160 adb install --no-incremental out/Dhara.apk
adb shell input keyevent KEYCODE_HOME
sleep 2
adb shell input swipe 270 810 270 100 430
sleep 2
adb exec-out screencap -p >out/launcher.png
adb shell cmd package query-activities --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p game.dhara | grep 'game.dhara/'
adb shell am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -n game.dhara/.Main
await_event FRAME_OK
sleep 2
adb exec-out screencap -p >out/launcher-start.png
adb shell am force-stop game.dhara
adb shell pm clear game.dhara >/dev/null
for sample in 0 1 2 roof;do
 ride=$sample
 adb shell am force-stop game.dhara
 adb logcat -c
 pasture=false
 if [ "$sample" = roof ];then ride=0;pasture=true;fi
 timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei mount "$ride" --ez pasture "$pasture"
 await_event FRAME_OK
 adb shell input tap 756 418
 await_event "RIDING true $ride"
 await_event 'PAGE 2'
 sleep 2
 adb shell screenrecord --size 960x540 --bit-rate 4500000 --time-limit 10 /sdcard/gait-$sample.mp4 >out/gait-$sample.log 2>&1 &
 record_pid=$!
 sleep 1
 adb shell input swipe 91 395 93 253 2350
 await_event MOVE_OK
 adb shell input swipe 305 220 760 220 800
 adb shell input swipe 91 395 93 253 2900
 wait "$record_pid"
 adb pull /sdcard/gait-$sample.mp4 out/gait-$sample.mp4
 test -s out/gait-$sample.mp4
done
test "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1
adb shell am force-stop game.dhara
timeout 12 adb emu kill
wait "$avd_pid" || true
boot_avd
# Wait for Android services to settle before launching the first activity.
sleep 15
test "$(adb shell getprop sys.boot_completed | tr -d "\r")" = 1
test "$(adb shell getprop ro.kernel.qemu | tr -d "\r")" = 1
adb uninstall game.dhara
# Two signed packages, one fresh emulator, identical route and scripted gesture.
# Clear package data only on this ephemeral test AVD.
for version in control Dhara;do
 probe=0
 if [ "$version" = flat ];then probe=19;else timeout 160 adb install "out/$version.apk";fi
 adb logcat -c
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ez pairedRoute true --ei probe "$probe"
 for j in {1..45};do if adb logcat -d -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
 adb logcat -d -s Dhara|grep FRAME_OK
 adb shell input tap 756 418
 for j in {1..45};do if adb logcat -d -s Dhara|grep 'PAGE 2';then break;fi;sleep 1;done
 adb logcat -d -s Dhara|grep 'PAGE 2'
 sleep 5
 adb exec-out screencap -p >out/$version-approach.png
 adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
 adb shell input swipe 105 401 143 284 5900
 adb shell dumpsys SurfaceFlinger --timestats -dump >out/$version-moving.txt
 adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
 adb logcat -d -s Dhara >out/$version-route.txt
 grep MOVE_OK out/$version-route.txt
 grep SAMPLE out/$version-route.txt | tail -6
 grep 'CELL_CHANGE cached=true' out/$version-route.txt
 adb exec-out screencap -p >out/$version-arrival.png
 python3 frames.py out/$version-moving.txt
 adb shell am force-stop game.dhara
 if [ "$version" = flat ];then adb shell pm clear game.dhara;continue;fi
 # Fixed benchmark through the same in-game button on both builds.
 adb shell pm clear game.dhara
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main --ez profile true
 benchpid=$(adb shell pidof game.dhara | tr -d "\r")
 test -n "$benchpid"
 for j in {1..45};do if adb logcat -d --pid="$benchpid" -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
 adb logcat --pid="$benchpid" -s Dhara >out/$version-rail.txt &
 tracepid=$!
 adb shell input tap 104 485
 for j in {1..90};do if adb logcat -d --pid="$benchpid" -s Dhara|grep TRIAL_DONE;then break;fi;sleep 1;done
 sleep 1
 kill "$tracepid" || true
 wait "$tracepid" || true
 grep TRIAL_FILE_OK out/$version-rail.txt
 if [ "$version" = Dhara ];then
  grep "WEIGHT_ETC false" out/$version-rail.txt
  grep -E 'warmCells=[1-7] ' out/$version-rail.txt | tail -2
  grep -qE 'warmCells=[1-7] ' out/$version-rail.txt
 fi
 python3 rail.py out/$version-rail.txt
 adb shell am force-stop game.dhara
 # Same binary, no changes to tier, ground scans, clip distances or route.
 if [ "$version" = Dhara ] && [ "${WEIGHT_PAIR:-false}" = true ];then
  for mode in packed1 packed2 raw2;do
   packed=true; if [ "$mode" = raw2 ];then packed=false;fi
   adb shell pm clear game.dhara
   adb logcat -c
   adb shell am start -W -n game.dhara/.Main --ez profile true --ez packedWeights "$packed"
   benchpid=$(adb shell pidof game.dhara | tr -d "\r")
   test -n "$benchpid"
   for j in {1..45};do if adb logcat -d --pid="$benchpid" -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
   adb logcat --pid="$benchpid" -s Dhara >out/$mode-rail.txt &
   tracepid=$!
   adb shell input tap 104 485
   for j in {1..90};do if adb logcat -d --pid="$benchpid" -s Dhara|grep TRIAL_DONE;then break;fi;sleep 1;done
   sleep 1
   kill "$tracepid" || true
   wait "$tracepid" || true
   grep TRIAL_FILE_OK out/$mode-rail.txt
   grep "WEIGHT_ETC $packed" out/$mode-rail.txt
   python3 rail.py out/$mode-rail.txt
   adb shell am force-stop game.dhara
  done
 fi
 if [ "$version" = Dhara ] && [ "${RIVAL_PAIR:-false}" = true ];then
  for mode in rawA rawB blocksB;do
   packed=false; raw=true; if [ "$mode" = blocksB ];then packed=true; raw=false;fi
   adb shell pm clear game.dhara
   adb logcat -c
   adb shell am start -W -n game.dhara/.Main --ez profile true --ez rawRival "$raw"
   benchpid=$(adb shell pidof game.dhara | tr -d "\r")
   test -n "$benchpid"
   for j in {1..45};do if adb logcat -d --pid="$benchpid" -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
   adb logcat --pid="$benchpid" -s Dhara >out/$mode-rail.txt &
   tracepid=$!
   adb shell input tap 104 485
   for j in {1..90};do if adb logcat -d --pid="$benchpid" -s Dhara|grep TRIAL_DONE;then break;fi;sleep 1;done
   sleep 1
   kill "$tracepid" || true
   wait "$tracepid" || true
   grep TRIAL_FILE_OK out/$mode-rail.txt
   grep "RIVAL_IMAGE $packed" out/$mode-rail.txt
   python3 rail.py out/$mode-rail.txt
   adb shell am force-stop game.dhara
  done
  python3 rival_report.py out/{Dhara,rawA,rawB,blocksB}-rail.txt
 fi
 if [ "$version" = Dhara ] && [ "${MASK_PAIR:-false}" = true ];then
  for mode in normalA splitA splitB normalB;do
   extra=false
   case "$mode" in split*) extra=true;; esac
   if [ "$mode" = normalA ] || [ "$mode" = splitB ];then
    timeout 12 adb emu kill
    wait "$avd_pid" || true
    boot_avd
    sleep 15
    adb shell pm path game.dhara | grep package:
   fi
   adb shell pm clear game.dhara
   adb logcat -c
   adb shell am start -W -n game.dhara/.Main --ez profile true --ez splitMasks "$extra"
   benchpid=$(adb shell pidof game.dhara | tr -d "\r")
   test -n "$benchpid"
   for j in {1..45};do if adb logcat -d --pid="$benchpid" -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
   adb logcat --pid="$benchpid" -s Dhara >out/$mode-rail.txt &
   tracepid=$!
   adb shell input tap 104 485
   for j in {1..90};do if adb logcat -d --pid="$benchpid" -s Dhara|grep TRIAL_DONE;then break;fi;sleep 1;done
   sleep 1
   kill "$tracepid" || true
   wait "$tracepid" || true
   grep TRIAL_FILE_OK out/$mode-rail.txt
   grep -m1 QTRACE out/$mode-rail.txt
   grep -m1 "SPLIT_MASK $extra " out/$mode-rail.txt
   python3 rail.py out/$mode-rail.txt
   adb shell am force-stop game.dhara
   adb shell pm clear game.dhara
   adb logcat -c
   adb shell am start -W -n game.dhara/.Main --ez profile true --ez pairedRoute true --ez splitMasks "$extra"
   await_event FRAME_OK
   adb shell input tap 756 418
   await_event 'PAGE 2'
   sleep 5
   adb exec-out screencap -p >out/$mode-street.png
   adb shell am force-stop game.dhara
  done
 fi
 if [ "$version" = Dhara ] && [ "${QUEUE_PAIR:-false}" = true ];then
  for mode in extraA extraB normalB;do
   extra=true; if [ "$mode" = normalB ];then extra=false;fi
   adb shell pm clear game.dhara
   adb logcat -c
   adb shell am start -W -n game.dhara/.Main --ez profile true --ez thirdTicket "$extra"
   benchpid=$(adb shell pidof game.dhara | tr -d "\r")
   test -n "$benchpid"
   for j in {1..45};do if adb logcat -d --pid="$benchpid" -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
   adb logcat --pid="$benchpid" -s Dhara >out/$mode-rail.txt &
   tracepid=$!
   adb shell input tap 104 485
   for j in {1..90};do if adb logcat -d --pid="$benchpid" -s Dhara|grep TRIAL_DONE;then break;fi;sleep 1;done
   sleep 1
   kill "$tracepid" || true
   wait "$tracepid" || true
   grep TRIAL_FILE_OK out/$mode-rail.txt
   grep -m1 QTRACE out/$mode-rail.txt
   python3 rail.py out/$mode-rail.txt
   adb shell am force-stop game.dhara
  done
  python3 worker_report.py out/{Dhara,extraA,extraB,normalB}-rail.txt
  python3 occupancy.py out/{Dhara,extraA,extraB,normalB}-rail.txt
 fi
 # Orchards is a diagnostic fixture only. The older control still uses taps.
 adb shell pm clear game.dhara
 adb logcat -c
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ez orchard true --ez pairedRoute true --ez traceCover true --ei probe "$probe"
 for j in {1..45};do if adb logcat -d -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
 adb logcat -d -s Dhara|grep FRAME_OK
 if [ "$version" != Dhara ];then adb shell input tap 756 233; adb shell input tap 756 233;fi
 sleep 1
 adb exec-out screencap -p >out/$version-site.png
 adb shell input tap 756 418
 for j in {1..45};do if adb logcat -d -s Dhara|grep 'PAGE 2';then break;fi;sleep 1;done
 adb logcat -d -s Dhara|grep 'PAGE 2'
 sleep 5
 adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
 adb shell input swipe 105 401 105 265 5900
 adb shell dumpsys SurfaceFlinger --timestats -dump >out/$version-orchard.txt
 adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
 adb logcat -d -s Dhara >out/$version-trees.txt
 grep MOVE_OK out/$version-trees.txt
 grep SAMPLE out/$version-trees.txt | tail -6
 adb exec-out screencap -p >out/$version-orchard.png
 python3 frames.py out/$version-orchard.txt
 if [ "$version" = Dhara ];then
  # Trace only the added turn, outside the paired performance window.
  timeout 8 adb shell atrace --async_start -b 8192 gfx view >/dev/null || true
 fi
 # Keep diagnostic turns outside the measured straight traversal.
 adb shell input swipe 650 265 355 265 1250
 adb shell input swipe 105 401 105 265 5500
 adb shell input swipe 355 265 650 265 1250
 sleep 1
 adb logcat -d --pid="$(adb shell pidof game.dhara | tr -d '\r')" -s Dhara >out/$version-turn.txt
 if [ "$version" = Dhara ];then
  timeout 15 adb shell atrace --async_stop gfx view | python3 swap_trace.py out/$version-turn.txt >out/swap.txt
  cat out/swap.txt
 fi
 adb exec-out screencap -p >out/$version-turn.png
 echo "Post-route memory $version"
 adb shell dumpsys meminfo game.dhara | grep TOTAL || true
 adb shell am force-stop game.dhara
 adb shell 'p=$(pm path game.dhara | head -1 | cut -d: -f2); echo Installed-APK-bytes; stat -c %s "$p"; echo Installed-code-KiB; du -sk "$(dirname "$p")"' || true
 # Start paired video fixtures with equally fresh compositor and codec services.
 timeout 12 adb emu kill
 wait "$avd_pid" || true
 boot_avd
 sleep 15
 adb shell pm path game.dhara | grep package:
 # Timed animation replay at the default and reduced submission caps.
 for slow in false true;do
  adb shell pm clear game.dhara
  adb logcat -c
  timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ez footCheck true --ez slowView "$slow"
  for j in {1..45};do if adb logcat -d -s Dhara|grep ENTER_AT;then break;fi;sleep 1;done
  adb shell screenrecord --size 960x540 --bit-rate 3500000 --time-limit 13 /sdcard/feet.mp4 >out/feet.log 2>&1 &
  rec=$!
  sleep .5
  adb shell input tap 756 418
  wait "$rec"
  adb pull /sdcard/feet.mp4 out/$version-feet-$slow.mp4
  adb logcat -d -s Dhara |grep 'SOLE ' >out/$version-feet-$slow.txt
  python3 feet.py out/$version-feet-$slow.txt
  adb shell am force-stop game.dhara
 done
 if [ "$version" = Dhara ];then
  for old in true false;do
   adb shell pm clear game.dhara
   adb logcat -c
   timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ez footCheck true --ez lowCheck true --ez oldLow "$old"
   for j in {1..45};do if adb logcat -d -s Dhara|grep ENTER_AT;then break;fi;sleep 1;done
   adb shell input tap 756 418
   sleep 6
   adb exec-out screencap -p >out/low-step-$old.png
   sleep 6
   adb logcat -d -s Dhara |grep 'SOLE ' >out/low-step-$old.txt
   python3 feet.py out/low-step-$old.txt
   adb shell am force-stop game.dhara
  done
  for old in true false;do
   adb shell pm clear game.dhara
   adb logcat -c
   timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ez footCheck true --ez reverseCheck true --ez forwardReplay "$old"
   for j in {1..45};do if adb logcat -d -s Dhara|grep ENTER_AT;then break;fi;sleep 1;done
   adb shell input tap 756 418
   sleep 6
   adb exec-out screencap -p >out/reverse-step-$old.png
   sleep 6
   adb logcat -d -s Dhara |grep 'SOLE ' >out/reverse-step-$old.txt
   python3 feet.py out/reverse-step-$old.txt
   adb shell am force-stop game.dhara
  done
  for old in true false;do
   adb shell pm clear game.dhara
   adb logcat -c
   timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ez footCheck true --ez sideCheck true --ez forwardReplay "$old"
   for j in {1..45};do if adb logcat -d -s Dhara|grep ENTER_AT;then break;fi;sleep 1;done
   adb shell input tap 756 418
   adb shell screenrecord --size 960x540 --bit-rate 3500000 --time-limit 15 /sdcard/side.mp4 >out/side.log 2>&1 &
   rec=$!
   sleep 9
   adb exec-out screencap -p >out/side-step-$old.png
   wait "$rec"
   adb pull /sdcard/side.mp4 out/side-step-$old.mp4
   adb logcat -d -s Dhara |grep 'SOLE ' >out/side-step-$old.txt
   python3 feet.py out/side-step-$old.txt
   adb shell am force-stop game.dhara
  done
  for old in true false;do
   adb shell pm clear game.dhara
   adb logcat -c
   timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ez footCheck true --ez diagonalCheck true --ez forwardReplay "$old"
   for j in {1..45};do if adb logcat -d -s Dhara|grep ENTER_AT;then break;fi;sleep 1;done
   adb shell input tap 756 418
   adb shell screenrecord --size 960x540 --bit-rate 3500000 --time-limit 15 /sdcard/diag.mp4 >out/side.log 2>&1 &
   rec=$!
   sleep 9
   adb exec-out screencap -p >out/diag-step-$old.png
   wait "$rec"
   adb pull /sdcard/diag.mp4 out/diag-step-$old.mp4
   adb logcat -d -s Dhara |grep 'SOLE ' >out/diag-step-$old.txt
   python3 feet.py out/diag-step-$old.txt
   adb shell am force-stop game.dhara
  done
 fi
 # Paired static shop and exterior, identical camera hook on both builds.
 for street in 1 2 3 4 5 6 7 8 9 10 11 12;do
  # Isolate the street gallery after the stair video on both sides of the pair.
  if [ "$street" = 1 ] || [ "$street" = 4 ] || [ "$street" = 5 ];then
   timeout 12 adb emu kill
   wait "$avd_pid" || true
   boot_avd
   sleep 15
   adb shell pm path game.dhara | grep package:
  fi
  for stairAttempt in 1 2; do
  # Hold both exterior views after two simulation seconds. The stair replay stays live.
  freeze=3
  if [ "$street" = 4 ];then
   freeze=0
   audio_before=$(adb shell pidof audioserver | tr -d '\r')
   test -n "$audio_before"
  fi
  adb logcat -c
  localTransfers=false
  if [ "$version" = Dhara ] && [ "$street" = 11 ];then localTransfers=true;fi
  timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ez localTransfers "$localTransfers" --ei tier 1 --ez merchant true --ei ward "$street" --ei probe "$freeze"
  for j in {1..45};do if adb logcat -d -s Dhara|grep FRAME_OK;then break;fi;sleep 1;done
  adb logcat -d -s Dhara|grep FRAME_OK
  adb shell input tap 756 418
  for j in {1..45};do if adb logcat -d -s Dhara|grep 'PAGE 2';then break;fi;sleep 1;done
  adb logcat -d -s Dhara|grep MERCHANT_ROOM
  if [ "$localTransfers" = true ];then adb logcat -d -s Dhara | grep CELL_SLICE | tail -3;fi
  sleep 6
  adb logcat -d -s Dhara | grep 'PAGE ' | tail -1 | grep 'PAGE 2'
  adb exec-out screencap -p >out/$version-street-$street.png
  if [ "$street" = 4 ];then
   adb shell screenrecord --size 960x540 --bit-rate 3000000 --time-limit 6 /sdcard/mill.mp4 >/dev/null 2>&1 &
   rec=$!
   sleep 1
   adb shell input swipe 105 401 105 260 1950
   wait "$rec" || {
    rc=$?
    if [ "$rc" != 139 ] || [ "$stairAttempt" != 1 ];then exit "$rc";fi
    adb logcat -b crash -d | grep -F '>>> screenrecord <<<'
    adb shell pidof game.dhara
    adb logcat -d -s Dhara | grep UPSTAIRS
    adb shell am force-stop game.dhara
    echo "AVD recorder crashed after stair input. Replay one fresh stair fixture."
    continue
   }
   audio_after=$(adb shell pidof audioserver | tr -d '\r')
   echo "STAIR_AUDIO $version $audio_before $audio_after"
   test "$audio_after" = "$audio_before"
   adb pull /sdcard/mill.mp4 out/$version-mill.mp4
   adb logcat -d -s Dhara | grep UPSTAIRS
   adb exec-out screencap -p >out/$version-mill.png
  fi
  adb shell am force-stop game.dhara
  break
  done
 done
 if [ "$version" = control ];then adb uninstall game.dhara;else adb shell pm clear game.dhara;fi
done
# Keep paired routes together, then start a fresh compositor before shader tests.
timeout 12 adb emu kill
wait "$avd_pid" || true
boot_avd
sleep 15
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
adb shell pm path game.dhara | grep package:
# Interleaved 2x2 replay. QA launches only. Fixed scene, route and display.
if git log -1 --format=%s |grep -Fq '[draw-matrix]';then
 for district in town orchard;do
  orchard=false;endX=143;endY=284
  if [ "$district" = orchard ];then orchard=true;endX=105;endY=265;fi
  for half in A B;do
   order="baseline cache both sky"
   if [ "$half" = B ];then order="sky both cache baseline";fi
   for mode in $order;do
    old=true;sky=true
    case "$mode" in cache) old=false;; both) old=false;sky=false;; sky) sky=false;; esac
    adb shell pm clear game.dhara >/dev/null
    adb logcat -c
    tag=inputs-$district-$mode-$half
    timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ez orchard "$orchard" --ez pairedRoute true --ez legacyInputs "$old" --ez legacySky "$sky"
    await_event FRAME_OK
    adb shell input tap 756 418
    await_event 'PAGE 2'
    sleep 5
    adb exec-out screencap -p >out/$tag.png
    adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
    adb shell input swipe 105 401 "$endX" "$endY" 5900
    adb shell dumpsys SurfaceFlinger --timestats -dump >out/$tag-layer.txt
    adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
    adb logcat -d -s Dhara >out/$tag.txt
    grep MOVE_OK out/$tag.txt
    grep 'PARAMS ' out/$tag.txt |tail -2
    python3 frames.py out/$tag-layer.txt
    adb shell dumpsys meminfo game.dhara |grep 'TOTAL PSS' || true
    adb shell am force-stop game.dhara
   done
  done
  timeout 12 adb emu kill
  wait "$avd_pid" || true
  boot_avd
  sleep 15
 done
fi
# Same seed and camera, 324-line reference then 450-line Low.
for variant in reference light rawGround medium redraw unbatched instanced crowdFull crowdFar forceHud high dryLand oldFacade wetLand oldWater skyWater mirror glow mist grade combined fallback failMaterial failMist failTarget coverTest pulseView recover;do
 # Keep related toggle pairs together on fresh disposable AVDs. Never
 # restart inside a match, a timing pair or the continuous soak.
 case "$variant" in
  unbatched|oldWater|mist|fallback)
   timeout 12 adb emu kill
   wait "$avd_pid" || true
   boot_avd
   sleep 15
   adb shell pm path game.dhara | grep package:
   ;;
 esac
 raw=false; if [ "$variant" = rawGround ];then raw=true;fi
 probe=0;fx=0;ldr=false;hide=false;old=false;single=false
 if [ "$variant" = unbatched ];then probe=3;single=true;fi
 if [ "$variant" = oldFacade ];then old=true;fi
 if [ "$variant" = coverTest ];then probe=3;hide=true;fi
 case "$variant" in mirror) fx=1;; glow) fx=2;; mist) fx=4;; grade) fx=8;; combined|failMaterial|failMist|failTarget) fx=15;; fallback) fx=15;ldr=true;; esac
 if [ "$fx" -gt 0 ];then probe=17;fi
 case "$variant" in noActors) probe=1;; noProps) probe=2;; redraw) probe=3;; noLand) probe=4;; noBuildings) probe=5;; plainLand) probe=6;; bindPose) probe=7;; actorsOff) probe=8;; stillHud) probe=9;; forceHud) probe=10;; instanced) probe=11;; crowdFull) probe=12;; crowdFar) probe=13;; oldFacade) probe=15;; dryLand) probe=14;; wetLand) probe=15;; oldWater) probe=16;; skyWater) probe=17;; pulseView) probe=18;; esac
 tier=0
 if [ "$variant" = medium ];then tier=1;fi
 if [ "$variant" = oldFacade ] || [ "$variant" = high ] || { [ "$probe" -ge 14 ] && [ "$probe" -le 17 ]; };then tier=2;fi
 # Resize only at tier boundaries, not between every optical toggle.
 case "$variant" in
  high|oldWater|mist|fallback) adb shell wm size 800x1280;sleep 3;;
  coverTest) adb shell wm size 540x960;sleep 3;;
 esac
 echo "BENCH $variant"
 adb shell am force-stop game.dhara
 adb logcat -c
 ref=false
 if [ "$variant" = reference ];then ref=true;fi
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier "$tier" --ez "test$variant" true --ez rawTerrain "$raw" --ez reference "$ref" --ei probe "$probe" --ei optics "$fx" --ez ldr "$ldr" --ez oldFacade "$old" --ez coverTest "$hide" --ez singleDraw "$single"
 for step in {1..60};do
  if adb logcat -d -s Dhara | grep ENTER_AT;then break;fi
  sleep 1
 done
 read -r x y < <(adb logcat -d -s Dhara | tr -d '\r' | awk '/ENTER_AT/{x=$(NF-1); y=$NF} END{print x,y}')
 adb shell input tap "$x" "$y"
 for step in {1..60};do
  if adb logcat -d -s Dhara | grep 'PAGE 2';then break;fi
  sleep 1
 done
 adb logcat -d -s Dhara | grep 'PAGE 2'
 sleep 6
 adb logcat -d -s Dhara >out/$variant-warm.txt
 adb logcat -c
 adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
 sleep 13
 adb shell dumpsys SurfaceFlinger --timestats -dump | tee out/$variant-layer.txt | grep -Ei "SurfaceView|averageFPS|totalFrames|droppedFrames" | head -40 || true
 adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
 adb logcat -d -s Dhara >out/$variant.txt
 if grep -q "PAGE 6" out/$variant*.txt; then exit 1; fi
 adb shell dumpsys meminfo game.dhara | grep TOTAL || true
 adb exec-out screencap -p >out/$variant.png
 if [ "$probe" = 0 ];then out/venv/bin/python pixels.py out/$variant.png;fi
 python3 frames.py out/$variant-layer.txt
 grep VIEW out/$variant-warm.txt
 if [ "$variant" = rawGround ];then grep 'TERRAIN_ETC false' out/$variant-warm.txt;fi
 if [ "$variant" = light ];then grep TERRAIN_ETC out/$variant-warm.txt;fi
 if [ "$hide" = true ];then grep -E "nearCover=[1-9]" out/$variant.txt |tail -1;fi
 if [ "$ldr" = true ];then grep "OPTICS ready hdr=false" out/$variant-warm.txt;fi
 case "$variant" in
  recover)
   for marker in 'RECOVER pixels mask' 'RECOVER program river' 'RECOVER program land'; do
    grep -F "$marker" out/recover-warm.txt
   done
   if grep -q 'Renderer recovery exhausted' out/recover*.txt;then exit 1;fi;;
  failMaterial) grep 'SURFACE fallback' out/$variant-warm.txt;;
  failTarget) grep 'OPTICS fallback' out/$variant-warm.txt;;
  failMist) grep 'AIR fallback' out/$variant-warm.txt;grep 'OPTICS ready .*mask=11' out/$variant-warm.txt;;
  *) if [ "$fx" -gt 0 ];then grep "OPTICS ready" out/$variant-warm.txt;fi;;
 esac
 if [ "$tier" = 2 ];then adb shell am force-stop game.dhara;adb shell pm clear game.dhara;sleep 1;fi
 grep SAMPLE out/$variant.txt | tail -5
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
timeout -k 5 60 adb shell am start -W -n game.dhara/.Main

await_event FRAME_OK
adb shell input tap 104 485
await_event TRIAL_DONE
await_event TRIAL_FILE_OK
sleep 2
adb exec-out screencap -p >out/benchmark.png
adb logcat -d -s Dhara | grep -E 'displayed|GL callbacks|PSS snapshots'
adb shell am force-stop game.dhara
adb logcat -c
adb shell am start -W -n game.dhara/.Main
await_event FRAME_OK
adb shell input tap 102 430
await_event REPORT_REOPENED
sleep 1
adb exec-out screencap -p >out/reopened.png
adb shell input keyevent BACK
sleep 1
adb shell input tap 755 343
await_event 'PAGE 7'
adb shell input tap 720 148
await_event 'PAGE 8'
adb shell input swipe 781 355 715 355 520
await_event 'LAYOUT 3 x=2'
adb exec-out screencap -p >out/layout.png
adb shell input tap 400 130
adb shell input tap 551 130
sleep .5
adb shell input tap 480 494
sleep .5
adb shell input tap 311 180
sleep 2
adb exec-out screencap -p >out/portrait.png
adb shell input tap 311 180
sleep 1
adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null || true
adb shell input tap 756 418
await_event 'PAGE 2'
sleep 2
adb exec-out screencap -p >out/ferry.png
adb shell screenrecord --size 960x540 --bit-rate 3000000 --time-limit 13 /sdcard/drop.mp4 >out/drop.log 2>&1 &
drop_record=$!
sleep 1
adb shell input tap 840 377
await_event CANOPY
 adb exec-out screencap -p >out/deploy.png
adb exec-out screencap -p >out/glide.png
adb shell input swipe 105 400 130 290 950
await_event "LANDED alive=80"
adb exec-out screencap -p >out/touchdown.png
if wait "$drop_record";then adb pull /sdcard/drop.mp4 out/drop.mp4;else echo "Drop video unavailable";fi
for route in pin shore;do
# Replay an explicitly marked destination using the map touch surface.
adb shell am force-stop game.dhara
adb logcat -c
adb shell am start -W -n game.dhara/.Main --ez profile true --ez flight true --ez traceCover true
await_event FRAME_OK
sleep 1
adb shell input tap 756 418
await_event 'PAGE 2'
adb shell input tap 67 67
await_event 'PAGE 4'
adb exec-out screencap -p >out/$route-map.png
if [ "$route" = shore ];then
 adb shell input tap 470 94
 await_event 'GLIDE_PIN shore=true'
else
 adb shell input tap 373 391
 await_event GLIDE_PIN
fi
adb shell input tap 840 377
await_event CANOPY
 adb exec-out screencap -p >out/$route-deploy.png
sleep 3
adb exec-out screencap -p >out/$route-air.png
await_event 'LANDED alive=80' 130
await_event PIN_ARRIVAL
adb logcat -d --pid="$(adb shell pidof game.dhara | tr -d '\r')" -s Dhara >out/$route-events.txt
awk '/PIN_ARRIVAL/{n++;if ($NF+0>28)exit 1} END{if(n!=1)exit 1}' out/$route-events.txt
sleep 1
adb exec-out screencap -p >out/$route-land.png
done
# Reset the QA route to the exact ground-start profile used by the paired run.
adb shell am force-stop game.dhara
adb logcat -c
timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true
await_event FRAME_OK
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
adb exec-out screencap -p >out/ground-offer.png
adb shell input tap 821 165
await_event 'EQUIPPED 3'
sleep 1
adb shell input tap 550 506
await_event 'SLOT_ACTIVE 0'
sleep .35
adb exec-out screencap -p >out/slot.png
adb shell input tap 550 506
await_event 'SLOT_ACTIVE 3'
adb shell input tap 410 504
await_event 'HOLSTER true'
sleep .6
adb exec-out screencap -p >out/stowed.png
adb shell input tap 882 352
await_event 'FOLEY_STREAM 2'
sleep .75
adb shell input tap 410 504
await_event 'HOLSTER false'
# Verify both transitions before the long recorded sprint in a live round.
adb shell input tap 798 455
await_event 'LOW_POSE true'
sleep .65
adb shell input tap 798 455
await_event 'LOW_POSE false'
sleep .7
adb shell input tap 781 245
await_event 'SECONDARY 3 true'
adb exec-out screencap -p >out/alternate.png
adb shell screenrecord --size 960x540 --bit-rate 4000000 --time-limit 21 /sdcard/traverse.mp4 >out/record.log 2>&1 &
capture=$!
# Check jump before the long run can end a live round.
adb shell input tap 781 355
await_event 'JUMP_V 5'
sleep 1
adb shell input swipe 105 401 143 284 5200
adb shell input swipe 572 214 649 224 480
adb shell input tap 879 352
await_event MOVE_OK
await_event "CELL_CHANGE cached=true"
await_event LOOK_UP
await_event ATTACK_UP
sleep .9
adb shell dumpsys SurfaceFlinger --timestats -dump | grep -Ei "SurfaceView|averageFPS|totalFrames|droppedFrames" | head -40 || true
adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null || true
adb exec-out screencap -p >out/after.png
out/venv/bin/python pixels.py out/after.png
# The recorded live match can end between closing the map and pressing pause.
# Verify map, pause and real in-process restart together on a fresh round.
wait "$capture" || cat out/record.log
adb pull /sdcard/traverse.mp4 out/traverse.mp4 || true
adb shell am force-stop game.dhara
adb logcat -c
timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true
await_event FRAME_OK
adb shell input tap 756 418
await_event 'PAGE 2'
nextRound=2
adb shell input tap 56 62
await_event 'PAGE 4'
adb logcat -c
adb shell input tap 498 233
await_event 'PAGE 2'
adb shell input tap 907 41
await_event 'PAGE 3'
adb logcat -c
adb shell input tap 480 210
await_event "MATCH_LOAD round=$nextRound alive=80 time=0.0 hp=100.0 item=0 kills=0"
await_event 'PAGE 2'
adb exec-out screencap -p >out/reset.png
out/venv/bin/python pixels.py out/reset.png

# Separate indoor screen recording from profiling and benchmark activity.
adb shell am force-stop game.dhara
timeout 12 adb emu kill
wait "$avd_pid" || true
boot_avd
sleep 15
adb shell pm path game.dhara | grep package:
# Exercise the same meshes in the lobby and in the live match.
for mode in gada loft slowloft merchant;do
 adb shell am force-stop game.dhara
 adb logcat -c
 merchant=false
 if [ "$mode" = merchant ];then merchant=true;fi
 loft=false
 slow=false
 if [ "$mode" = slowloft ];then slow=true;loft=true;elif [ "$mode" = loft ];then loft=true;fi
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 1 --ei preview 2 --ez slowView "$slow" --ez gallery "$loft" --ez merchant "$merchant"
 await_event FRAME_OK
 sleep 2
 adb exec-out screencap -p >out/$mode-camp.png
 adb shell input tap 756 418
 await_event 'PAGE 2'
 if [ "$merchant" = true ];then await_event MERCHANT_ROOM;fi
 sleep 6
 adb exec-out screencap -p >out/$mode-game.png
 if [ "$loft" = true ];then
  adb shell screenrecord --size 960x540 --bit-rate 3000000 --time-limit 5 /sdcard/stairs.mp4 >/dev/null 2>&1 &
  record=$!
  sleep 1
  adb shell input swipe 105 401 105 260 1950
  # Software video encoding can consume part of a timed swipe. Only continue
  # when the live avatar has actually climbed part of this same staircase.
  stairpid=$(adb shell pidof game.dhara | tr -d "\r")
  sleep 1
  if ! adb logcat -d --pid="$stairpid" -s Dhara | grep -q UPSTAIRS;then
   adb logcat -d --pid="$stairpid" -s Dhara | grep 'STAIR_HEIGHT' | tail -1
   adb shell input swipe 105 401 105 260 1150
   sleep 1
  fi
  adb exec-out screencap -p >out/landing.png
  adb logcat -d -s Dhara | grep STAIR_HEIGHT | tail -6 || true
  await_event UPSTAIRS
  wait "$record"
  adb pull /sdcard/stairs.mp4 "out/$mode.mp4"
 fi
done

# Validate accessible difficulty, inventory pickup and a forced final-circle fixture.
adb shell am force-stop game.dhara
adb logcat -c
adb shell am start -W -n game.dhara/.Main --ez profile true
await_event FRAME_OK
adb shell input tap 108 372
await_event 'GENTLE true'
adb shell input tap 756 418
await_event 'PAGE 2'
adb shell input tap 824 36
await_event 'PAGE 5'
sleep 1
adb exec-out screencap -p >out/inventory.png
adb shell input tap 480 325
await_event 'PACK_PICKUP 3'
adb shell input tap 480 485
await_event 'PAGE 2'
adb shell am force-stop game.dhara
adb logcat -c
adb shell am start -W -n game.dhara/.Main --ez profile true --ez finishScene true
await_event FRAME_OK
adb shell input tap 108 372
await_event 'GENTLE false'
await_event 'VETERAN true'
adb shell input tap 108 372
await_event 'VETERAN false'
adb shell input tap 756 418
await_event 'PAGE 6'
sleep 1
adb exec-out screencap -p >out/outcome.png
adb shell input tap 480 325
await_event 'PAGE 0'
# Separate the video probes from the long profiling session on the CI AVD.
adb shell am force-stop game.dhara
timeout 12 adb emu kill
wait "$avd_pid" || true
boot_avd
# Wait for Android services to settle before launching the first activity.
sleep 15
test "$(adb shell getprop sys.boot_completed | tr -d "\r")" = 1
adb shell pm path game.dhara | grep package:
# Reverse the order on the second pass. Same game fixture and surface size.
# Camera feedback is momentary. Its full-window rate is not an isolated GPU timing.
for side in A B;do
 order="bare vest metal roll"
 if [ "$side" = B ];then order="roll metal vest bare";fi
 for sample in $order;do
  tag=cloth-$sample-$side
  mantle=true;plain=false;roll=false
  case "$sample" in bare) mantle=false;plain=true;; vest) plain=true;; roll) roll=true;; esac
  adb shell am force-stop game.dhara
  adb logcat -c
  timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei tier 2 --ei preview 3 --ez target true --ez mantle "$mantle" --ez plainVest "$plain" --ez rollTest "$roll"
  await_event FRAME_OK
  adb shell input tap 756 418
  await_event 'PAGE 2'
  sleep 3
  adb exec-out screencap -p >out/$tag.png
  adb shell dumpsys SurfaceFlinger --timestats -clear -enable >/dev/null
  adb shell input tap 882 352
  await_event "PRIMARY 3"
  await_event "FOLEY_STREAM 6"
  await_event 'IMPACT 3'
  sleep 6
  adb shell dumpsys SurfaceFlinger --timestats -dump >out/$tag-layer.txt
  adb shell dumpsys SurfaceFlinger --timestats -disable >/dev/null
  python3 frames.py out/$tag-layer.txt
  adb logcat -d -s Dhara >out/$tag.txt
  grep -m1 'VIEW 960x540' out/$tag.txt
 done
 adb shell am force-stop game.dhara
 timeout 12 adb emu kill
 wait "$avd_pid" || true
 boot_avd
 sleep 15
done
adb shell pm clear game.dhara
# Each action receives the same stationary virtual rival. This is restricted
# to the x86_64 profile entry. All taps go through the production HUD.
for item in 1 2 3 0 9 10;do
 case "$item" in 2|0)
  adb shell am force-stop game.dhara
  timeout 12 adb emu kill
  wait "$avd_pid" || true
  boot_avd
  sleep 15
  adb shell pm path game.dhara | grep package:
 esac
 for attempt in 1 2; do
 adb shell am force-stop game.dhara
 adb logcat -c
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei preview "$item" --ez target true --ez mantle true
 await_event FRAME_OK
 adb shell input tap 756 418
 await_event 'PAGE 2'
 sleep 2
 adb shell screenrecord --size 960x540 --bit-rate 3000000 --time-limit 5 /sdcard/item-$item-$attempt.mp4 >out/rec-$item-$attempt.txt 2>&1 &
 capture=$!
 sleep 1
 adb shell input tap 882 352
 await_event "PRIMARY $item"
 await_event "IMPACT $item"
 cue=$((3+item))
 if [ "$item" -ge 9 ];then cue=$item;fi
 await_event "FOLEY_STREAM $cue"
 await_event "FOLEY_STREAM 8"
 adb exec-out screencap -p >out/ping-$item.png
 if [ "$item" -ge 9 ];then
  sleep 1
  adb logcat -c
  adb shell input tap 781 245
  await_event "SECONDARY $item true"
  await_event "IMPACT $item"
  adb exec-out screencap -p >out/variant-$item.png
 fi
 if [ "$item" = 1 ];then
  sleep 1
  adb logcat -c
  adb shell input tap 781 245
  await_event 'CAST true'
  await_event 'IMPACT 1'
 fi
 if wait "$capture"; then
  adb pull "/sdcard/item-$item-$attempt.mp4" "out/action-$item.mp4"
  test -s "out/action-$item.mp4"
  break
 else
  rc=$?
  cat out/rec-$item-$attempt.txt
  if [ "$rc" != 139 ] || [ "$attempt" = 2 ];then exit "$rc";fi
  adb logcat -b crash -d | grep -F '>>> screenrecord <<<'
  adb shell pidof game.dhara
  echo "Recorder crashed. Replay the entire fixture once."
 fi
 done
 if [ "$item" = 3 ];then
  adb exec-out screencap -p >out/shoulder-base.png
  adb shell input tap 881 246
  await_event 'AIM_VIEW true'
  sleep 1
  adb exec-out screencap -p >out/shoulder-aim.png
  adb shell input tap 882 352
  adb exec-out screencap -p >out/shoulder-motion.png
  adb shell input swipe 105 400 148 335 1550
  await_event MOVE_OK
  await_event "FOLEY_STREAM 0"
  adb shell input tap 881 246
  await_event 'AIM_VIEW false'
  sleep 1
  adb exec-out screencap -p >out/shoulder-return.png
 fi
done
# Paired on one disposable emulator with identical graphics and assets.
for legacy in true; do
 for scene in room bow; do
  opts="--ei preview 3 --ez target true"
  if [ "$scene" = room ]; then opts="--ez merchant true --ei ward 4"; fi
  adb shell am force-stop game.dhara
  adb logcat -c
  timeout 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ez legacyPitch "$legacy" --ei tier 1 $opts
  await_event FRAME_OK
  adb shell input tap 756 418
  await_event 'PAGE 2'
  sleep 3
  prefix=out/pitch-$scene-$legacy
  adb exec-out screencap -p >"$prefix-base.png"
  adb shell input swipe 624 330 624 88 650
  sleep 1
  adb exec-out screencap -p >"$prefix-up.png"
  adb shell input tap 881 246
  await_event 'AIM_VIEW true'
  adb shell input swipe 624 90 624 478 620
  adb exec-out screencap -p >"$prefix-mid.png"
  adb shell input swipe 624 90 624 478 620
  sleep 1
  adb exec-out screencap -p >"$prefix-down.png"
  adb shell input tap 881 246
  adb shell input swipe 624 340 624 170 620
  adb shell input swipe 105 401 105 260 1950
  adb exec-out screencap -p >"$prefix-move.png"
  adb logcat -d -s Dhara >"$prefix.txt"
  adb shell pidof game.dhara
 done
done
for family in 10 17 18;do
 adb shell am force-stop game.dhara
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main --ez profile true --ei grove "$family" --ei probe 3
 await_event FRAME_OK
 adb shell input tap 756 418
 await_event "GROVE_VIEW $family"
 await_event 'PAGE 2'
 sleep 4
 adb exec-out screencap -p >out/grove-$family.png
 adb logcat -d --pid="$(adb shell pidof game.dhara | tr -d '\r')" -s Dhara >out/grove-$family.txt
 grep -m1 -E "CROWNS matched=[1-9]" out/grove-$family.txt
done
# High-only cloth detail must bind a skinned program on the live mount.
adb shell am force-stop game.dhara
adb logcat -c
timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei mount 0 --ei tier 2 --ei probe 15
await_event FRAME_OK
adb shell input tap 756 418
await_event 'RIDING true 0'
await_event 'CLOTH_DETAIL courier'
await_event 'CLOTH_DETAIL Mare'
adb shell input swipe 305 220 760 220 800
sleep 1
adb exec-out screencap -p >out/saddle-detail.png
adb shell am force-stop game.dhara
adb logcat -c
timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei mount 1 --ei tier 2 --ei probe 15
await_event FRAME_OK
adb shell input tap 756 418
await_event 'RIDING true 1'
await_event 'CLOTH_DETAIL courier'
await_event 'CLOTH_DETAIL Tusker'
adb shell input swipe 305 220 760 220 800
sleep 1
adb exec-out screencap -p >out/drape-detail.png
for ride in 0 1 2 3;do
 adb shell am force-stop game.dhara
 adb logcat -c
 timeout -k 5 60 adb shell am start -W -n game.dhara/.Main --ez profile true --ei mount "$ride"
 await_event FRAME_OK
 adb shell input tap 756 418
 await_event "RIDING true $ride"
 if [ "$ride" = 2 ];then
  await_event "PAGE 2"
  sleep 2
  adb shell input tap 882 352
  await_event "RESONANCE true"
  adb exec-out screencap -p >out/suncrest.png
  adb shell input tap 882 352
  await_event "RESONANCE false"
 fi
 await_event 'PAGE 2'
 sleep 2
 adb shell input swipe 91 395 93 253 1300
 await_event MOVE_OK
 if [ "$ride" = 0 ];then await_event 'FOLEY_STREAM 7';await_event 'FOLEY_STREAM 1';fi
 adb exec-out screencap -p >out/ride-$ride.png
 if [ "$ride" = 0 ];then
  adb shell input swipe 305 220 760 220 800
  sleep 1
  adb exec-out screencap -p >out/mare-side.png
 else
  adb shell input swipe 305 220 760 220 800
  sleep 1
  adb exec-out screencap -p >out/side-$ride.png
 fi
done

# Record a second ride out in open country, using real movement controls.
adb shell am force-stop game.dhara
adb logcat -c
adb shell am start -W -n game.dhara/.Main --ez profile true --ei mount 0 --ez pasture true
await_event FRAME_OK
adb shell input tap 756 418
await_event "RIDING true 0"
await_event "PAGE 2"
sleep 2
adb shell input swipe 305 220 760 220 800
sleep 1
adb exec-out screencap -p >out/pasture.png

# Optional sustained normal entry on our disposable emulator. No profiling intent,
# no data clear or restart of the app during the timed interval.
if [ "${LONG_CHECK:-false}" = true ];then
 adb shell am force-stop game.dhara
 timeout 12 adb emu kill
 wait "$avd_pid" || true
 boot_avd
 sleep 15
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main
 await_event FRAME_OK
 sleep 2
 live=$(adb shell pidof game.dhara | tr -d '\r')
 test -n "$live"
 adb shell input tap 756 418
 await_event 'PAGE 2'
 since=$SECONDS
 # Opt in on the first round only. Leave the stick untouched until arrival.
 adb shell input tap 67 67
 await_event 'PAGE 4'
 adb shell input tap 373 391
 sleep 1
 adb shell input tap 840 377
 await_event CANOPY
 for attempt in {1..180};do
  if adb logcat -d --pid="$live" -s Dhara | grep CHART_LAND;then break;fi
  sleep 1
 done
 await_event CHART_LAND
 adb logcat -d --pid="$live" -s Dhara >out/soak-chart.txt
 sample=0
 while [ $((SECONDS-since)) -lt 1800 ];do
  test "$(timeout 10 adb shell pidof game.dhara | tr -d '\r')" = "$live"
  page=$(adb logcat -d -s Dhara | awk '/PAGE [0-9]/{p=$NF} END{print p}' | tr -d '\r')
  case "$page" in
   6) adb shell input tap 480 269 ;;
   2) timeout 12 adb shell input swipe 105 400 130 290 2050 ;;
   1) sleep 1 ;;
   *) echo "Unexpected soak state $page";exit 1 ;;
  esac
  if [ $((SECONDS-since)) -ge "$sample" ];then
   echo "SOAK t=$((SECONDS-since)) page=$page"
   adb shell dumpsys meminfo game.dhara | grep TOTAL | head -1 | tee -a out/soak-memory.txt
   adb exec-out screencap -p >out/soak-$sample.png
   sample=$((sample+120))
  fi
  sleep 2
 done
 test "$(adb shell pidof game.dhara | tr -d '\r')" = "$live"
 adb logcat -d -s Dhara >out/soak-events.txt
 adb logcat -d -b events | grep -E 'am_(anr|crash).*game[.]dhara' >out/soak-errors.txt || true
 test ! -s out/soak-errors.txt
 grep -q MOVE_OK out/soak-events.txt
 grep -q FREE_LAND out/soak-events.txt
 grep 'MATCH_LOAD' out/soak-events.txt | tail -3
 echo "SOAK_OK seconds=$((SECONDS-since)) landed=$(grep -c LANDED out/soak-events.txt) rounds=$(grep -c MATCH_LOAD out/soak-events.txt)"
fi
# Disposable emulator only. The exact signed fallback is verified separately
# from the rebuilt instrumented control. Never replace a signing key.
if [ -f out/delivered/Dhara.apk ] && [ "$(adb shell getprop ro.kernel.qemu | tr -d '\r')" = 1 ];then
 # Isolate the upgrade probe from accumulated video and GLES session state.
 adb shell am force-stop game.dhara
 timeout 12 adb emu kill
 wait "$avd_pid" || true
 boot_avd
 sleep 15
 adb shell pm path game.dhara | grep package:
 echo "160c02b3f40e73739c46e07bb70d03fd8a1605605078a5334855612ddc8a6d0e  out/delivered/Dhara.apk" | sha256sum -c -
 signer="$ANDROID_HOME/build-tools/35.0.0/apksigner"
 for package in out/delivered/Dhara.apk out/Dhara.apk;do
   "$signer" verify --print-certs "$package" | grep 'certificate SHA-256'
 done
 adb uninstall game.dhara
 adb install out/delivered/Dhara.apk
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main
 await_event FRAME_OK
 adb shell input tap 104 373
 await_event 'GENTLE true'
 sleep 1
 adb shell am force-stop game.dhara
 if adb install -r out/Dhara.apk >out/update.txt 2>&1;then
   echo 'Upgrade accepted'
 else
   grep 'INSTALL_FAILED_UPDATE_INCOMPATIBLE' out/update.txt
 fi
 adb logcat -c
 adb shell am start -W -n game.dhara/.Main
 await_event FRAME_OK
 adb shell input tap 104 373
 await_event 'GENTLE false'
 echo 'Saved preference survived the upgrade attempt'
fi
