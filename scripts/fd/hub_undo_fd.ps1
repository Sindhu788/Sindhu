# FD UNDO: puts every folder moved by hub_move.ps1 back to its old path. NO deletes except the hidden compat JUNCTION at the old path (rmdir, never recursive).
# Reads docs\FOLDER_MOVES (FD_MOVES.csv). Default = dry run (checks every precondition, prints the steps, changes nothing).
#   powershell -File scripts\fd\hub_undo_fd.ps1            -> dry run
#   powershell -File scripts\fd\hub_undo_fd.ps1 -Apply     -> really restores (owner decision; NOT run by Claude)
param([switch]$Apply, [string]$Csv = 'D:\sindhu_m2\docs\FD_MOVES.csv')
$ErrorActionPreference = 'Stop'
$rows = Import-Csv -Path $Csv
$bad = 0; $n = 0
foreach ($r in $rows) {
    $src = $r.source; $dst = $r.destination; $n++
    $item = Get-Item -LiteralPath $src -Force -ErrorAction SilentlyContinue
    $isJ = $item -and $item.LinkType -eq 'Junction' -and (($item.Target -join '') -ieq $dst)
    if (-not $isJ) { Write-Output "PRECONDITION FAIL: $src is not a junction to $dst"; $bad++; continue }
    if (-not (Test-Path -LiteralPath $dst)) { Write-Output "PRECONDITION FAIL: $dst missing"; $bad++; continue }
    $restore = if ($r.method -like 'git worktree*') { "git -C D:\sindhu_m2 worktree move `"$dst`" `"$src`"" } else { "Move-Item -LiteralPath `"$dst`" -Destination `"$src`"" }
    Write-Output ("{0,2}. rmdir (junction only) {1}  then  {2}" -f $n, $src, $restore)
    if ($Apply) {
        cmd /c rmdir "$src"
        if (Test-Path -LiteralPath $src) { throw "junction not removed: $src" }
        if ($r.method -like 'git worktree*') { git -C D:\sindhu_m2 worktree move $dst $src; if ($LASTEXITCODE) { throw "worktree move failed: $dst" } }
        else { Move-Item -LiteralPath $dst -Destination $src }
    }
}
# loose notes: move back to the D: root
foreach ($f in 'sindhu_m1_after.txt', 'sindhu_m1_baseline.txt', 'sindhu_m1_build.txt', 'sindhu_m1_build_dbg.txt', 'sindhu_m2_push.txt') {
    $s = "D:\SINDHU_HUB\09_Reports_and_Docs\old_notes\$f"
    if (Test-Path -LiteralPath $s) { Write-Output "     move back $s -> D:\$f"; if ($Apply) { Move-Item -LiteralPath $s -Destination "D:\$f" } }
}
if ($Apply) { "UNDO done: $n folders restored. The hub folder itself and its READMEs/shortcuts were left in place (delete nothing by hand unless you are sure)." }
else { "DRY RUN ok: $($n - $bad) of $n steps valid, $bad precondition failures. Nothing changed." }
