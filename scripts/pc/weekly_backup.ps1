# GGM L6 - weekly COPY of release files and research reports into the Google Drive for desktop folder (it then syncs to the owner's Drive).
# Copy only: nothing is ever deleted, on D: or in Drive. Keys (D:\sindhu_keys) are NOT copied here: they stay an owner USB task.
# If Google Drive for desktop is not installed -> BLOCKED message (owner step: install it and sign in; see docs/PC_STATE.md).
$ErrorActionPreference = "Stop"
$candidates = @("G:\My Drive", "G:\Meri Drive", (Join-Path $env:USERPROFILE "Google Drive\My Drive"), (Join-Path $env:USERPROFILE "My Drive"), (Join-Path $env:USERPROFILE "Google Drive"))
$drive = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $drive) {
    Write-Output "BLOCKED: Google Drive for desktop folder not found (looked in: $($candidates -join '; ')). Owner: install Google Drive for desktop and sign in, then run again."
    exit 3
}
$stamp = (Get-Date).ToString("yyyy-MM-dd")
$dest = Join-Path $drive "SINDHU backups"
New-Item -ItemType Directory -Force $dest | Out-Null
# robocopy without /MIR or /PURGE: copies new / changed files, never deletes anything at the destination.
robocopy "D:\sindhu_releases" (Join-Path $dest "sindhu_releases") /E /XO /R:1 /W:2 /NP /NFL /NDL | Out-Null
robocopy "D:\sindhu_m2\docs\research" (Join-Path $dest "research_reports") /E /XO /R:1 /W:2 /NP /NFL /NDL | Out-Null
"$stamp copied releases + research reports to $dest" | Out-File -Append -Encoding utf8 (Join-Path $dest "backup_log.txt")
Write-Output "OK: copied to $dest (copy only, nothing deleted). Keys are NOT included: keep the USB backup."
