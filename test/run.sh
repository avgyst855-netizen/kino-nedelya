#!/bin/bash
set -x
O=test/out; rm -rf $O; mkdir -p $O
shot(){ sleep "${2:-3}"; adb exec-out screencap -p > $O/$1.png; }
key(){ adb shell input keyevent $1; }
adb install -r test/KinoNedelya.apk
adb shell am start -n kz.dima.kino/.MainActivity
shot 00_splash 3
shot 01_home 40
key 20; shot 02_top 6
key 19; key 19; shot 03_nav 2
key 22; key 23; shot 04_digest 4
key 19; key 22; key 22; key 22; key 23; shot 05_youtube 6
key 20; key 23; shot 06_modal 3
key 23; shot 07_ytplay 25
key 23; shot 08_ytpause 3
key 4; shot 09_back 4
adb logcat -d | grep -i -E "chromium|kino|AndroidRuntime" | tail -200 > $O/log.txt
