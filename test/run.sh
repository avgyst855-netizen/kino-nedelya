#!/bin/bash
set -x
O=test/out; rm -rf $O; mkdir -p $O
shot(){ sleep "${2:-3}"; adb exec-out screencap -p > $O/$1.png; }
key(){ adb shell input keyevent $1; }
adb install -r test/KinoNedelya.apk
adb shell am start -n kz.dima.kino/.MainActivity
shot 01_home 40
key 20; shot 02_top 6
key 20; shot 03_new 6
key 20; shot 04_series 6
key 23; shot 05_modal 4
key 4; key 19; key 19; key 19; key 19; shot 06_nav 2
key 22; key 22; key 22; key 23; shot 07_youtube 10
adb logcat -d | grep -i -E "chromium|kino|AndroidRuntime" | tail -200 > $O/log.txt
