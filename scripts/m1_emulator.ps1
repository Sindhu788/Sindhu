# Mobile P1: create (once) and start an Android 36 emulator "sindhu36" from D:\dev\android-sdk. No system settings are changed.
$env:ANDROID_SDK_ROOT = "D:\dev\android-sdk"; $env:ANDROID_HOME = "D:\dev\android-sdk"; $env:JAVA_HOME = "D:\dev\jdk17"
$avdRoot = Join-Path $env:USERPROFILE ".android\avd"
New-Item -ItemType Directory -Force "$avdRoot\sindhu36.avd" | Out-Null
if (-not (Test-Path "$avdRoot\sindhu36.ini")) {
  "avd.ini.encoding=UTF-8`npath=$avdRoot\sindhu36.avd`npath.rel=avd\sindhu36.avd`ntarget=android-36" | Out-File -Encoding ascii "$avdRoot\sindhu36.ini"
  @"
avd.ini.encoding=UTF-8
AvdId=sindhu36
avd.ini.displayname=SINDHU test phone
abi.type=x86_64
hw.cpu.arch=x86_64
hw.cpu.ncore=2
hw.ramSize=2048
vm.heapSize=256
disk.dataPartition.size=4G
image.sysdir.1=system-images\android-36\google_apis\x86_64\
tag.id=google_apis
tag.display=Google APIs
target=android-36
hw.lcd.width=1080
hw.lcd.height=2340
hw.lcd.density=420
hw.keyboard=yes
hw.gpu.enabled=yes
hw.gpu.mode=swiftshader_indirect
PlayStore.enabled=false
"@ | Out-File -Encoding ascii "$avdRoot\sindhu36.avd\config.ini"
}
& "D:\dev\android-sdk\emulator\emulator.exe" -avd sindhu36 -no-snapshot -no-audio -no-boot-anim -gpu swiftshader_indirect
