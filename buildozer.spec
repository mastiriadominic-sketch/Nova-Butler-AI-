[app]
title = Nova Butler AI
package.name = novabutler
package.domain = org.hacker01
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,kivy,plyer,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,ACCESS_NETWORK_STATE,CALL_PHONE,FLASHLIGHT,CAMERA,RECORD_AUDIO
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
