# GGM L4 - daily research data refresh (research only; never touches live paper trading or the sealed fresh data).
# Runs research.ggm.history download + check at LOW priority and logs to D:\sindhu_research_data\logs\refresh_YYYY-MM-DD.log.
# The history module itself stops at the research cut-off day 2026-11-04 (sealed fresh data starts 2026-11-05).
$ErrorActionPreference = "Continue"
$repo = "D:\sindhu_m2"
$py = "D:\sindhu_venv_stable\Scripts\python.exe"
$logDir = "D:\sindhu_research_data\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir ("refresh_" + (Get-Date).ToUniversalTime().ToString("yyyy-MM-dd") + ".log")
try { (Get-Process -Id $PID).PriorityClass = "BelowNormal" } catch { }
Set-Location $repo
"$((Get-Date).ToUniversalTime().ToString('s'))Z start" | Out-File -Append -Encoding utf8 $log
foreach ($step in @("download", "check")) {
    & $py -m research.ggm.history $step *>> $log
    "$((Get-Date).ToUniversalTime().ToString('s'))Z $step exit $LASTEXITCODE" | Out-File -Append -Encoding utf8 $log
}
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $repo "scripts\pc\disk_check.ps1") *>> $log
