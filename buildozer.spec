[app]

title = Housefly Run
package.name = houseflyrun
package.domain = com.houseflyrun

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,wav,mp3,json

version = 1.0

requirements = python3==3.12.9,hostpython3==3.12.9,kivy,android,jnius,https://github.com/MichaelStott/KivMob/archive/refs/heads/master.zip

orientation = portrait
fullscreen = 1

android.permissions = INTERNET,ACCESS_NETWORK_STATE

android.api = 36
android.minapi = 23

android.ndk = 25b
android.archs = arm64-v8a

android.accept_sdk_license = True

android.gradle_dependencies = com.google.android.gms:play-services-ads:25.2.0
android.enable_androidx = True

[buildozer]

log_level = 2
warn_on_root = 1
p4a.branch = develop
