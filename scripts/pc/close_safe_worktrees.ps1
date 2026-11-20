# GGM L2 - FOR THE OWNER ONLY. Lists git worktrees and, only with -Apply, closes the SAFE ones with `git worktree remove`.
# SAFE = no uncommitted changes AND the branch tip is already contained in origin/codex/trading-intelligence (nothing would be lost).
# Default is a dry run: it only prints what it WOULD do. Never touches D:\sindhu (main checkout), D:\sindhu_m2, D:\sindhu_h1, the keys or releases.
# Closing a worktree removes its folder copy of the code; the branch and every commit stay in git (git branch still lists them).
# Usage (PowerShell):   .\scripts\pc\close_safe_worktrees.ps1            (dry run)
#                       .\scripts\pc\close_safe_worktrees.ps1 -Apply     (really close the safe ones)
param([switch]$Apply)

$ErrorActionPreference = "Stop"
$keep = @("D:/sindhu", "D:/sindhu_m2", "D:/sindhu_h1")
Set-Location D:\sindhu
git fetch -q origin codex/trading-intelligence
$list = git worktree list --porcelain | Where-Object { $_ -like "worktree *" } | ForEach-Object { $_.Substring(9) }
foreach ($w in $list) {
    if ($keep -contains $w) { Write-Output "KEEP (in use)      $w"; continue }
    $dirty = (git -C $w status --porcelain | Measure-Object -Line).Lines
    git -C $w merge-base --is-ancestor HEAD origin/codex/trading-intelligence
    $merged = ($LASTEXITCODE -eq 0)
    if ($dirty -gt 0) { Write-Output "KEEP (uncommitted $dirty)  $w"; continue }
    if (-not $merged) { Write-Output "KEEP (commits not on the deploy branch)  $w"; continue }
    if ($Apply) {
        git worktree remove $w
        Write-Output "CLOSED             $w"
    } else {
        Write-Output "WOULD CLOSE (dry run; add -Apply)  $w"
    }
}
