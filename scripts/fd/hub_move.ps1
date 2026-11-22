# FD Phase 2.3: move related D: folders into D:\SINDHU_HUB groups. NO deletes (same-drive rename only), every step logged.
#   -DryRun (default)  : checks every precondition, prints what it would do, changes nothing
#   -Apply             : does the moves
# Safety per folder: source exists, destination absent, no junction/symlink inside the source, git worktrees must be clean and unlocked,
# file count + byte total measured before and after (must be equal, else STOP). After a move a HIDDEN compat junction is left at the old path
# (so scripts / .claude launch.json keep working); it is removed only with `rmdir` (never recursive).
param([switch]$Apply, [string]$Log = 'D:\sindhu_m2\docs\FOLDER_MOVES.csv', [string]$Undo = 'D:\sindhu_m2\scripts\fd\hub_undo_fd.ps1')
$ErrorActionPreference = 'Stop'
$Hub = 'D:\SINDHU_HUB'
$Git = 'D:\sindhu_m2'   # worktree commands run from here (shared repo)

$plan = @(
  # worktrees (clean, no processes): git worktree move
  @('D:\sindhu_g2', "$Hub\02_Worktrees\g2", 'worktree'), @('D:\sindhu_n1', "$Hub\02_Worktrees\n1", 'worktree'),
  @('D:\sindhu_p12', "$Hub\02_Worktrees\p12", 'worktree'), @('D:\sindhu_p13', "$Hub\02_Worktrees\p13", 'worktree'),
  @('D:\sindhu_p2', "$Hub\02_Worktrees\p2", 'worktree'), @('D:\sindhu_p3', "$Hub\02_Worktrees\p3", 'worktree'),
  @('D:\sindhu_p4', "$Hub\02_Worktrees\p4", 'worktree'), @('D:\sindhu_recovery', "$Hub\02_Worktrees\recovery", 'worktree'),
  @('D:\sindhu_s1', "$Hub\02_Worktrees\s1", 'worktree'), @('D:\sindhu_wtA', "$Hub\02_Worktrees\wtA", 'worktree'),
  @('D:\sindhu_clean', "$Hub\02_Worktrees\clean", 'worktree'),
  # market data
  @('D:\sindhu_data', "$Hub\05_Market_Data\data", 'folder'), @('D:\sindhu_older_data', "$Hub\05_Market_Data\older_data", 'folder'),
  @('D:\sindhu_p12_data', "$Hub\05_Market_Data\p12_data", 'folder'), @('D:\sindhu_p13_data', "$Hub\05_Market_Data\p13_data", 'folder'),
  @('D:\sindhu_research_data', "$Hub\05_Market_Data\research_data", 'folder'),
  # research runs
  @('D:\sindhu_g1_run', "$Hub\06_Research_Runs\g1_run", 'folder'), @('D:\sindhu_school_run', "$Hub\06_Research_Runs\school_run", 'folder'),
  @('D:\sindhu_p4_dev2', "$Hub\06_Research_Runs\p4_dev2", 'folder'), @('D:\sindhu_suites', "$Hub\06_Research_Runs\suites", 'folder'),
  # small backups (the 11 GB backup_phase0 stays in place on purpose)
  @('D:\sindhu_backups', "$Hub\07_Backups\backups", 'folder'), @('D:\sindhu_backup_day4', "$Hub\07_Backups\backup_day4", 'folder'),
  @('D:\sindhu_backup_venv_20261104', "$Hub\07_Backups\backup_venv_20261104", 'folder'),
  # caches
  @('D:\sindhu_g1_cache', "$Hub\11_Caches_and_Temp\g1_cache", 'folder'), @('D:\sindhu_p4_cache', "$Hub\11_Caches_and_Temp\p4_cache", 'folder')
)

function Measure-Tree([string]$p) {
    $files = 0; $bytes = 0L; $links = 0; $errs = 0
    $stack = New-Object System.Collections.Stack; $stack.Push($p)
    while ($stack.Count) {
        $d = $stack.Pop()
        try {
            foreach ($e in [System.IO.Directory]::EnumerateFileSystemEntries($d)) {
                $a = [System.IO.File]::GetAttributes($e)
                if ($a -band [System.IO.FileAttributes]::ReparsePoint) { $links++; continue }
                if ($a -band [System.IO.FileAttributes]::Directory) { $stack.Push($e) }
                else { $files++; try { $bytes += ([System.IO.FileInfo]$e).Length } catch { $errs++ } }
            }
        } catch { $errs++ }
    }
    [pscustomobject]@{ Files = $files; Bytes = $bytes; Links = $links; Errs = $errs }
}

$locked = (git -C $Git worktree list --porcelain) -join "`n"
$rows = @(); $undoLines = @(); $problems = 0
foreach ($it in $plan) {
    $src, $dst, $kind = $it
    $why = $null
    if (-not (Test-Path -LiteralPath $src)) { $why = 'source missing' }
    elseif ((Get-Item -LiteralPath $src -Force).LinkType) { $why = 'source is already a link' }
    elseif (Test-Path -LiteralPath $dst) { $why = 'destination exists' }
    if (-not $why) {
        $m = Measure-Tree $src
        if ($m.Links -gt 0) { $why = "contains $($m.Links) junction/symlink(s)" }
        elseif ($kind -eq 'worktree') {
            $porc = @(git -C $src status --porcelain 2>$null).Count
            $srcFwd = $src.Replace('\', '/')
            if ($porc -gt 0) { $why = "worktree not clean ($porc files)" }
            else {
                $blk = ($locked -split "`n`n|`r`n`r`n") | Where-Object { $_ -match ('(?im)^worktree ' + [regex]::Escape($srcFwd) + '\s*$') } | Select-Object -First 1
                if (-not $blk) { $why = 'not registered as a git worktree' } elseif ($blk -match '(?im)^locked') { $why = 'worktree locked' }
            }
        }
    }
    if ($why) { Write-Output ("SKIP  {0}: {1}" -f $src, $why); $problems++; continue }
    if (-not $Apply) { Write-Output ("WOULD {0} -> {1} ({2}; {3} files, {4:N1} MB)" -f $src, $dst, $kind, $m.Files, ($m.Bytes / 1MB)); continue }
    # --- apply ---
    New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
    if ($kind -eq 'worktree') { git -C $Git worktree move $src $dst; if ($LASTEXITCODE) { throw "git worktree move failed for $src" } }
    else { Move-Item -LiteralPath $src -Destination $dst }
    $after = Measure-Tree $dst
    if ($after.Files -ne $m.Files -or $after.Bytes -ne $m.Bytes -or $after.Errs -ne $m.Errs) {
        throw ("MISMATCH after moving {0}: before {1} files {2} B, after {3} files {4} B - STOPPED (nothing deleted; move it back with: Move-Item '{5}' '{0}')" -f $src, $m.Files, $m.Bytes, $after.Files, $after.Bytes, $dst)
    }
    cmd /c mklink /J "$src" "$dst" | Out-Null
    attrib +h "$src" /L
    $ok = (Get-Item -LiteralPath $src -Force).LinkType -eq 'Junction'
    if (-not $ok) { throw "compat junction missing at $src" }
    $rows += [pscustomobject]@{ source = $src; destination = $dst; size_bytes = $m.Bytes; files = $m.Files; time = (Get-Date).ToString('s'); method = $(if ($kind -eq 'worktree') { 'git worktree move' } else { 'Move-Item (same-drive rename)' }); compat_junction = $src + ' (hidden)' }
    Write-Output ("MOVED {0} -> {1} ({2} files, {3:N1} MB, equal before/after, hidden junction left)" -f $src, $dst, $m.Files, ($m.Bytes / 1MB))
}
if ($Apply -and $rows.Count) {
    if (Test-Path $Log) { $rows | Export-Csv -Path $Log -Append -NoTypeInformation -Encoding UTF8 } else { $rows | Export-Csv -Path $Log -NoTypeInformation -Encoding UTF8 }
}
"summary: planned $($plan.Count), moved $($rows.Count), skipped $problems, apply=$Apply"
