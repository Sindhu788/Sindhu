# Mobile P1: build debug + release (AAB) with the local toolchain in D:\dev. Output to D:\sindhu_m1_build.txt
$env:Path = "D:\dev\flutter\bin;D:\dev\jdk17\bin;D:\dev\android-sdk\platform-tools;$env:Path"
$env:JAVA_HOME = "D:\dev\jdk17"; $env:ANDROID_HOME = "D:\dev\android-sdk"; $env:ANDROID_SDK_ROOT = "D:\dev\android-sdk"
Set-Location D:\sindhu_m1\mobile
& flutter build apk --debug *> D:\sindhu_m1_build.txt
"DEBUG EXIT $LASTEXITCODE" | Out-File -Append D:\sindhu_m1_build.txt
& flutter build appbundle --release *>> D:\sindhu_m1_build.txt
"RELEASE EXIT $LASTEXITCODE" | Out-File -Append D:\sindhu_m1_build.txt
& flutter doctor -v *> D:\dev\doctor.txt
"BUILD DONE" | Out-File -Append D:\sindhu_m1_build.txt
