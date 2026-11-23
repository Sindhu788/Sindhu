# Mobile P2 A2-A5: signing secrets -> tag -> watch the cloud build -> download -> verify. Run AFTER `gh auth login` worked once.
# Never prints a secret: values go from D:\sindhu_keys straight into `gh secret set` through stdin; temp files are wiped.
param([string]$Version = "0.2.0")
$ErrorActionPreference = "Stop"
$gh = "D:\dev\gh\bin\gh.exe"
$repo = "Sindhu788/Sindhu"
$tag = "mobile-v$Version"
$out = "D:\sindhu_releases\$Version"
& $gh auth status | Out-Null; if ($LASTEXITCODE -ne 0) { throw "gh is not logged in: run  D:\dev\gh\bin\gh.exe auth login --web  first" }

# --- A2 secrets (names only in logs)
$props = @{}
Get-Content D:\sindhu_keys\key.properties | ForEach-Object { if ($_ -match '^(\w+)=(.*)$') { $props[$Matches[1]] = $Matches[2] } }
$tmp = Join-Path $env:TEMP ("ks_" + [guid]::NewGuid().ToString("N") + ".b64")
try {
  [IO.File]::WriteAllText($tmp, [Convert]::ToBase64String([IO.File]::ReadAllBytes("D:\sindhu_keys\sindhu-upload.jks")))
  Get-Content -Raw $tmp | & $gh secret set SINDHU_UPLOAD_KEYSTORE_B64 --repo $repo
  $props["storePassword"] | & $gh secret set SINDHU_KEYSTORE_PASSWORD --repo $repo
  $props["keyPassword"] | & $gh secret set SINDHU_KEY_PASSWORD --repo $repo
  $props["keyAlias"] | & $gh secret set SINDHU_KEY_ALIAS --repo $repo
  "secrets set: SINDHU_UPLOAD_KEYSTORE_B64, SINDHU_KEYSTORE_PASSWORD, SINDHU_KEY_PASSWORD, SINDHU_KEY_ALIAS"
} finally {
  if (Test-Path $tmp) { $len = (Get-Item $tmp).Length; [IO.File]::WriteAllBytes($tmp, (New-Object byte[] $len)); Remove-Item $tmp -Force }
  $props.Clear()
}

# --- A3/A5 tag + watch
Set-Location D:\sindhu_h1
if (-not (& git tag -l $tag)) { & git tag -a $tag -m "SINDHU mobile $Version" }
& git push origin "refs/tags/$tag"
Start-Sleep -Seconds 15
$run = (& $gh run list --repo $repo --workflow mobile.yml --branch $tag --limit 1 --json databaseId -q ".[0].databaseId")
"run id: $run   https://github.com/$repo/actions/runs/$run"
& $gh run watch $run --repo $repo --exit-status
if ($LASTEXITCODE -ne 0) { throw "release run failed: see the link above" }

# --- download + verify
New-Item -ItemType Directory -Force $out | Out-Null
& $gh run download $run --repo $repo --name "sindhu-release-$tag" --dir $out
Set-Location $out
$bad = 0
Get-Content SHA256SUMS.txt | ForEach-Object {
  $want, $name = $_ -split '\s+', 2
  $got = (Get-FileHash $name.Trim() -Algorithm SHA256).Hash.ToLower()
  if ($got -ne $want) { "CHECKSUM MISMATCH $name"; $bad++ } else { "checksum ok $name" }
}
$env:SINDHU_KS_PW = ((Get-Content D:\sindhu_keys\key.properties | Select-String '^storePassword=').ToString() -replace '^storePassword=', '')
$local = (& D:\dev\jdk17\bin\keytool.exe -list -v -keystore D:\sindhu_keys\sindhu-upload.jks -alias upload -storepass:env SINDHU_KS_PW 2>$null | Select-String "SHA256:").ToString().Trim()
Remove-Item Env:\SINDHU_KS_PW
$built = (Get-Content signature.txt | Select-String "SHA256:" | Select -First 1).ToString().Trim()
"upload key : $local"
"built AAB  : $built"
if ($local -and $built -and ($local.Split(':',2)[1].Trim() -eq $built.Split(':',2)[1].Trim())) { "SIGNATURE MATCHES the upload key" } else { "signature check: compare the two lines above (they must be equal)" }
Get-ChildItem $out | Select Name, Length
if ($bad) { throw "checksum problems" }
