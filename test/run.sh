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
key 20; shot 03_down2 6
key 22; key 22; shot 04_right2 2
key 20; key 20; shot 05_down4 3
key 19; shot 06_up 2
key 23; shot 07_modal 3
key 20; shot 08_modal_down 1
key 19; key 21; shot 08b_modal_first 1
key 23; shot 09_vk_open 20
key 20; shot 10_vk_nav1 2
key 20; key 20; key 20; shot 11_vk_nav4 3
key 23; shot 12_vk_click 15
key 23; shot 13_vk_play 10
key 4; shot 14_back1 4
key 4; key 4; key 4; shot 15_back_home 4
adb shell pm list packages | grep -i -E "vk|browser|chrome" > $O/pkgs.txt
adb logcat -d | grep -i -E "chromium|kino|AndroidRuntime" | tail -200 > $O/log.txt
