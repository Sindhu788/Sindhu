# SINDHU Mobile P1: installs JDK 17, Flutter stable and the Android SDK into D:\dev (user level, no admin, no system settings).
# Every download is checksum-verified when the publisher gives a checksum. Re-runnable: finished steps are skipped.
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
$dev = "D:\dev"; $dl = "$dev\downloads"
New-Item -ItemType Directory -Force $dev, $dl | Out-Null
function Log($m) { "$(Get-Date -Format s) $m" | Tee-Object -Append -FilePath "$dev\setup.log" }

# 1. JDK 17 (Eclipse Temurin)
if (-not (Test-Path "$dev\jdk17\bin\java.exe")) {
  $meta = Invoke-RestMethod "https://api.adoptium.net/v3/assets/latest/17/hotspot?architecture=x64&image_type=jdk&os=windows&vendor=eclipse"
  $pkg = $meta[0].binary.package
  Log "JDK: $($pkg.name)"
  Invoke-WebRequest -UseBasicParsing $pkg.link -OutFile "$dl\jdk17.zip"
  if ((Get-FileHash "$dl\jdk17.zip" -Algorithm SHA256).Hash.ToLower() -ne $pkg.checksum.ToLower()) { throw "JDK checksum mismatch" }
  Expand-Archive "$dl\jdk17.zip" "$dev\jdk_tmp" -Force
  Move-Item (Get-ChildItem "$dev\jdk_tmp" -Directory | Select -First 1).FullName "$dev\jdk17"
  Remove-Item "$dev\jdk_tmp" -Recurse -Force
  Log "JDK ok"
}
$env:JAVA_HOME = "$dev\jdk17"; $env:Path = "$dev\jdk17\bin;$env:Path"

# 2. Android cmdline-tools
$sdk = "$dev\android-sdk"
if (-not (Test-Path "$sdk\cmdline-tools\latest\bin\sdkmanager.bat")) {
  Invoke-WebRequest -UseBasicParsing "https://dl.google.com/android/repository/commandlinetools-win-16111833_latest.zip" -OutFile "$dl\cmdtools.zip"
  if ((Get-FileHash "$dl\cmdtools.zip" -Algorithm SHA1).Hash.ToLower() -ne "57d04f2d75eb8e8fffc5000a987e5de4b5a63e9d") { throw "cmdline-tools checksum mismatch" }
  Expand-Archive "$dl\cmdtools.zip" "$sdk\ct_tmp" -Force
  New-Item -ItemType Directory -Force "$sdk\cmdline-tools" | Out-Null
  Move-Item "$sdk\ct_tmp\cmdline-tools" "$sdk\cmdline-tools\latest"
  Remove-Item "$sdk\ct_tmp" -Recurse -Force
  Log "cmdline-tools ok"
}
$env:ANDROID_HOME = $sdk; $env:ANDROID_SDK_ROOT = $sdk

# 3. Flutter stable
if (-not (Test-Path "$dev\flutter\bin\flutter.bat")) {
  Invoke-WebRequest -UseBasicParsing "https://storage.googleapis.com/flutter_infra_release/releases/stable/windows/flutter_windows_3.50.0-stable.zip" -OutFile "$dl\flutter.zip"
  if ((Get-FileHash "$dl\flutter.zip" -Algorithm SHA256).Hash.ToLower() -ne "35fb843409c80a1c69b64bbae1756bba437222f909622d83540e266e1759aab8") { throw "Flutter checksum mismatch" }
  Expand-Archive "$dl\flutter.zip" $dev -Force
  Log "Flutter ok"
}
$env:Path = "$dev\flutter\bin;$sdk\platform-tools;$sdk\cmdline-tools\latest\bin;$sdk\emulator;$env:Path"

# 4. SDK packages + licenses (Android SDK licenses are accepted for this local developer install, as the owner asked)
$pk = @("platform-tools", "platforms;android-36", "build-tools;36.0.0", "emulator", "system-images;android-36;google_apis;x86_64")
$yes = ("y`n" * 40)
$ErrorActionPreference = "Continue"     # native tools print warnings on stderr; they must not stop the script
$yes | & "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" --sdk_root=$sdk --licenses *>> "$dev\setup.log"
foreach ($p in $pk) { Log "sdkmanager $p"; $yes | & "$sdk\cmdline-tools\latest\bin\sdkmanager.bat" --sdk_root=$sdk $p *>> "$dev\setup.log" }

# 5. Flutter config
& flutter config --android-sdk $sdk --jdk-dir "$dev\jdk17" --no-analytics *>> "$dev\setup.log"
& flutter --disable-analytics *>> "$dev\setup.log"
$yes | & flutter doctor --android-licenses *>> "$dev\setup.log"
& flutter precache --android *>> "$dev\setup.log"
& flutter doctor -v *> "$dev\doctor.txt"
Log "SETUP DONE"
