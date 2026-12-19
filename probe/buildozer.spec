[app]
title = 유준스타즈 BS
package.name = yujunbs
package.domain = org.yujunstars
source.dir = .
source.include_exts = py,ttf,db,png,json
source.exclude_dirs = tests,.buildozer,bin,__pycache__,.github
source.exclude_patterns = brawl_orig.py,test_*.py,tests_*.py,apply_patches.py
version = 1.0
requirements = python3,pygame==2.6.1,paho-mqtt
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #0a0e1c
android.permissions = INTERNET,ACCESS_NETWORK_STATE
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
android.logcat_filters = *:S python:D

[buildozer]
log_level = 2
warn_on_root = 0
