[app]
title = YAZAN AI BUG HUNTER
package.name = yazanbughunter
package.domain = org.yazanai
source.dir = .
source.include_exts = py,json
version = 1.0
requirements = python3,kivy,requests,certifi,urllib3,charset-normalizer,idna
p4a.branch = develop
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 36
android.ndk = 29
android.accept_sdk_license = True
android.skip_update = True
android.minapi = 24
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
