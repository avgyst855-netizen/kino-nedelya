#!/bin/bash
set -x
O=test/out; rm -rf $O; mkdir -p $O
shot(){ sleep "${2:-3}"; adb exec-out screencap -p > $O/$1.png; }
key(){ adb shell input keyevent $1; }
adb shell settings put global window_animation_scale 0
adb install -r test/KinoNedelya.apk
adb logcat -c
adb shell am start -n kz.dima.kino/.MainActivity
shot 01_start 30
key 20; shot 02_down1 2
key 20; shot 03_top 8
key 20; shot 04_yt 8
key 23; shot 05_ytmodal 3
key 4; key 20; shot 06_films 6
adb logcat -d | grep -i -E "chromium|kino|AndroidRuntime" | tail -200 > $O/log.txt
