# GGM L5 - start one pre-registered research run overnight at LOW priority (research only; never touches live paper trading).
# Example:
#   .\scripts\pc\run_research.ps1 -PreregMd docs\preregistration\PR-20261120-abc123.md -Sha <64 hex> -Job research.some.module:run -Config '{"end":"2026-10-31"}'
param([Parameter(Mandatory = $true)][string]$PreregMd, [Parameter(Mandatory = $true)][string]$Sha,
      [Parameter(Mandatory = $true)][string]$Job, [string]$Config = "{}")
$repo = "D:\sindhu_m2"
$py = "D:\sindhu_venv_stable\Scripts\python.exe"
$logDir = "D:\sindhu_research_data\logs"
New-Item -ItemType Directory -Force $logDir | Out-Null
$out = Join-Path $logDir ("run_" + (Get-Date).ToUniversalTime().ToString("yyyyMMdd_HHmmss") + ".log")
Set-Location $repo
$p = Start-Process -FilePath $py -ArgumentList @("-m", "research.ggm.runner", "--prereg-md", $PreregMd, "--sha", $Sha, "--job", $Job, "--config", $Config) `
    -RedirectStandardOutput $out -NoNewWindow -PassThru
try { $p.PriorityClass = "BelowNormal" } catch { }
$p.WaitForExit()
Write-Output "exit $($p.ExitCode); log $out"
