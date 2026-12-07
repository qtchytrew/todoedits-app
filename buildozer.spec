[app]
title = RaghavUltraEdit
package.name = raghavultraedit
package.domain = org.raghav.ultraedit
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt
version = 2.0

requirements = python3,kivy==2.3.0,ffmpeg

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES,READ_MEDIA_VIDEO,READ_MEDIA_AUDIO

android.api = 33
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a

android.add_manifest_placeholders = requestLegacyExternalStorage:true

[buildozer]
log_level = 2
warn_on_root = 1
