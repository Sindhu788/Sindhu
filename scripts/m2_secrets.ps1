# Mobile P2 A2: set the 4 release-signing secrets on GitHub from D:\sindhu_keys. Values go through stdin only; never printed.
$ErrorActionPreference = "Stop"
$gh = "D:\dev\gh\bin\gh.exe"; $repo = "Sindhu788/Sindhu"
$props = @{}
Get-Content D:\sindhu_keys\key.properties | ForEach-Object { if ($_ -match '^(\w+)=(.*)$') { $props[$Matches[1]] = $Matches[2] } }
$tmp = Join-Path $env:TEMP ("ks_" + [guid]::NewGuid().ToString("N") + ".b64")
try {
  [IO.File]::WriteAllText($tmp, [Convert]::ToBase64String([IO.File]::ReadAllBytes("D:\sindhu_keys\sindhu-upload.jks")))
  Get-Content -Raw $tmp | & $gh secret set SINDHU_UPLOAD_KEYSTORE_B64 --repo $repo
  $props["storePassword"] | & $gh secret set SINDHU_KEYSTORE_PASSWORD --repo $repo
  $props["keyPassword"] | & $gh secret set SINDHU_KEY_PASSWORD --repo $repo
  $props["keyAlias"] | & $gh secret set SINDHU_KEY_ALIAS --repo $repo
} finally {
  if (Test-Path $tmp) { $len = (Get-Item $tmp).Length; [IO.File]::WriteAllBytes($tmp, (New-Object byte[] $len)); Remove-Item $tmp -Force }
  $props.Clear()
}
& $gh secret list --repo $repo
