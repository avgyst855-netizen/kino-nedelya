#!/bin/bash
set -x
O=test/out; rm -rf $O; mkdir -p $O
shot(){ sleep "${2:-3}"; adb exec-out screencap -p > $O/$1.png; }
key(){ adb shell input keyevent $1; }
adb install -r test/KinoNedelya.apk
adb shell am start -n kz.dima.kino/.MainActivity
shot 01_home 40
key 19; shot 02_nav 2
key 22; key 22; key 22; key 22; key 23; shot 03_youtube 6
key 20; key 23; shot 04_modal 3
key 23; shot 05_ytplay 30
key 23; shot 06_ytpause 3
key 4; shot 07_back 4
key 4; key 19; key 19; shot 08_nav 2
key 22; key 22; key 22; key 23; shot 09_uk 15
key 20; key 20; shot 10_uk2 6
adb logcat -d | grep -i -E "chromium|kino|AndroidRuntime" | tail -200 > $O/log.txt
