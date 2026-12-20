
[app]

title = Shadow Adventure

package.name = shadowadventure
package.domain = org.shadowadventure

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas

version = 1.0.0

requirements = python3==3.13.1,hostpython3==3.13.1,kivy

orientation = landscape
fullscreen = 1

android.api = 35
android.minapi = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1
