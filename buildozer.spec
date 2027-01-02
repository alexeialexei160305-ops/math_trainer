[app]
title = Math Trainer
package.name = mathtrainer
package.domain = org.example

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,mp4,ttf,json,conf,mdl,fst,int,ie,dubm,mat,stats
source.include_patterns = assets/model/*
source.include_dirs = assets
source.exclude_dirs = bin, .git, __pycache__, .buildozer, .github

version = 1.1

# ВАЖНО: версии python3/hostpython3/kivy НЕ пинуем. python-for-android (develop)
# сам подбирает проверенную связку. Пин "python3==3.13.9, kivy==2.3.1" ломал
# сборку: kivy 2.3.1 не компилируется Cython'ом под Python 3.13+.
requirements = python3, hostpython3, kivy, pyjnius, setuptools, android, vosk, ffpyplayer

android.permissions = RECORD_AUDIO, INTERNET, READ_EXTERNAL_STORAGE, WRITE_EXTERNAL_STORAGE

android.api = 34
android.minapi = 24
# SDK уже установлен в образе раннера — указываем путь, чтобы buildozer
# не качал устаревшие commandlinetools (6514223) и не падал на sdkmanager.
android.sdk_path = /usr/local/lib/android/sdk
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

# Версии build-tools и NDK задаёт сам buildozer — не переопределяем.
android.add_libs_arm64_v8a = libs/arm64-v8a/*.so

p4a.branch = develop

# Локальные рецепты — обход kivy/python-for-android#3344:
# ffpyplayer 4.5.1 не собирается с ffmpeg 8.0.1 (там удалили libavcodec/avfft.h).
p4a.local_recipes = ./p4a_recipes

orientation = portrait
fullscreen = 0

[buildozer]
log_level = 2
warn_on_root = 1
