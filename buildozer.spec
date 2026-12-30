[app]
title = Rota
package.name = rota
package.domain = org.rota
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,db
version = 0.1
requirements = python3,flask,sqlite3
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.archs = arm64-v8a
p4a.bootstrap = webview

[buildozer]
log_level = 2
warn_on_root = 1
