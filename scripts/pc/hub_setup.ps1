# NX N2: builds the owner hub D:\SINDHU_HUB (NOT D:\SINDHU: Windows is case-insensitive, that name IS the repo D:\sindhu).
# - creates plain folders and DIRECTORY JUNCTIONS (shortcuts) to the LIVE folders; nothing LIVE is moved or copied
# - moves only SAFE-ARCHIVE folders (same drive, rename) into 9_Archive
# - writes docs/FOLDER_JUNCTIONS.csv, docs/FOLDER_MOVES.csv and an UNDO script (scripts/pc/hub_undo.ps1)
# - NEVER deletes files. A junction is removed ONLY with rmdir (that removes the shortcut, never the target).
# - D:\sindhu_keys is never linked, moved or copied.
# Usage: .\hub_setup.ps1 -DryRun    (prints only)      .\hub_setup.ps1   (does it)
param([switch]$DryRun)
$ErrorActionPreference = 'Stop'
$hub = 'D:\SINDHU_HUB'
$docs = 'D:\sindhu_m2\docs'
$junctions = @(
  @('1_Code\main', 'D:\sindhu'),
  @('1_Code\worktrees\h1_deploy', 'D:\sindhu_h1'), @('1_Code\worktrees\m2_work', 'D:\sindhu_m2'),
  @('1_Code\worktrees\m1', 'D:\sindhu_m1'), @('1_Code\worktrees\g1', 'D:\sindhu_g1'), @('1_Code\worktrees\g2', 'D:\sindhu_g2'),
  @('1_Code\worktrees\n1', 'D:\sindhu_n1'), @('1_Code\worktrees\p12', 'D:\sindhu_p12'), @('1_Code\worktrees\p13', 'D:\sindhu_p13'),
  @('1_Code\worktrees\p2', 'D:\sindhu_p2'), @('1_Code\worktrees\p3', 'D:\sindhu_p3'), @('1_Code\worktrees\p4', 'D:\sindhu_p4'),
  @('1_Code\worktrees\s1', 'D:\sindhu_s1'), @('1_Code\worktrees\wtA', 'D:\sindhu_wtA'), @('1_Code\worktrees\merge', 'D:\sindhu_merge'),
  @('1_Code\worktrees\clean', 'D:\sindhu_clean'), @('1_Code\worktrees\recovery', 'D:\sindhu_recovery'),
  @('2_Releases', 'D:\sindhu_releases'),
  @('4_Data\research_data', 'D:\sindhu_research_data'), @('4_Data\data', 'D:\sindhu_data'), @('4_Data\p12_data', 'D:\sindhu_p12_data'),
  @('4_Data\p13_data', 'D:\sindhu_p13_data'), @('4_Data\older_data', 'D:\sindhu_older_data'), @('4_Data\runtime', 'D:\sindhu_runtime'),
  @('4_Data\g1_run', 'D:\sindhu_g1_run'), @('4_Data\g1_cache', 'D:\sindhu_g1_cache'), @('4_Data\p4_cache', 'D:\sindhu_p4_cache'),
  @('4_Data\p4_dev2', 'D:\sindhu_p4_dev2'), @('4_Data\school_run', 'D:\sindhu_school_run'), @('4_Data\suites', 'D:\sindhu_suites'),
  @('5_Backups\backups', 'D:\sindhu_backups'), @('5_Backups\backup_day4', 'D:\sindhu_backup_day4'),
  @('5_Backups\backup_phase0', 'D:\sindhu_backup_phase0'), @('5_Backups\backup_venv_20261104', 'D:\sindhu_backup_venv_20261104'),
  @('6_Book\book_folder', 'D:\sindhu\book'),
  @('7_Reports\docs_m2', 'D:\sindhu_m2\docs'),
  @('8_Tools\venv_stable', 'D:\sindhu_venv_stable'), @('8_Tools\venv_data', 'D:\sindhu_venv_data'),
  @('8_Tools\venv_old', 'D:\sindhu_venv'), @('8_Tools\venv_backtest', 'D:\sindhu_venv_bt')
)
$moves = @(  # SAFE-ARCHIVE: no code, doc-script or scheduled-task reference (checked by git grep + Task Scheduler)
  @('D:\sindhu_m_run', '9_Archive\sindhu_m_run'),
  @('D:\sindhu_school_run_smoke', '9_Archive\sindhu_school_run_smoke')
)
$folders = '1_Code\worktrees','2_Releases_parent','3_Keys','4_Data','5_Backups','6_Book\cover','7_Reports','8_Tools','9_Archive','_outbox'
$jrows = @(); $mrows = @()
foreach ($f in $folders) { if ($f -notlike '*_parent') { $p = Join-Path $hub $f; if (-not (Test-Path $p)) { if ($DryRun) { "would mkdir $p" } else { New-Item -ItemType Directory -Path $p | Out-Null } } } }
foreach ($j in $junctions) {
  $link = Join-Path $hub $j[0]; $target = $j[1]
  if (-not (Test-Path $target)) { "SKIP (target missing) $target"; continue }
  if (Test-Path $link) { "exists $link"; $jrows += [pscustomobject]@{link = $link; target = $target; created = 'already'}; $undo += "cmd /c rmdir `"$link`""; continue }
  $parent = Split-Path $link -Parent
  if (-not (Test-Path $parent)) { if (-not $DryRun) { New-Item -ItemType Directory -Path $parent | Out-Null } }
  if ($DryRun) { "would junction $link -> $target" } else { cmd /c mklink /J "$link" "$target" | Out-Null; "junction $link -> $target" }
  $jrows += [pscustomobject]@{link = $link; target = $target; created = (Get-Date -Format s)}
  $undo += "cmd /c rmdir `"$link`""
}
foreach ($m in $moves) {
  $src = $m[0]; $dst = Join-Path $hub $m[1]
  if (-not (Test-Path $src)) { "SKIP move (missing) $src"; continue }
  if (Test-Path $dst) { "SKIP move (destination exists) $dst"; continue }
  $sz = (Get-ChildItem $src -Recurse -File -Force | Measure-Object Length -Sum).Sum; $n = (Get-ChildItem $src -Recurse -File -Force | Measure-Object).Count
  if ($DryRun) { "would move $src -> $dst ($n files, $sz bytes)" } else { Move-Item -LiteralPath $src -Destination $dst; "moved $src -> $dst" }
  $mrows += [pscustomobject]@{source = $src; destination = $dst; files = $n; bytes = $sz; time = (Get-Date -Format s)}
  $undo += "Move-Item -LiteralPath `"$dst`" -Destination `"$src`""
}
if (-not $DryRun) {
  $jrows | Export-Csv "$docs\FOLDER_JUNCTIONS.csv" -NoTypeInformation -Encoding utf8
  $mrows | Export-Csv "$docs\FOLDER_MOVES.csv" -NoTypeInformation -Encoding utf8
  $head = @('# UNDO for hub_setup.ps1 (generated). Moves archived folders back, then removes ONLY the junction shortcuts (rmdir, never recursive). Never deletes data.',
            'param([switch]$DryRun)', '$ErrorActionPreference = "Stop"',
            'function Step($c) { if ($DryRun) { "DRY: $c" } else { Invoke-Expression $c } }')
  $steps = @()
  foreach ($m in $mrows) { $steps += ("Step 'Move-Item -LiteralPath ""{0}"" -Destination ""{1}""'" -f $m.destination, $m.source) }
  foreach ($j in $jrows) { $steps += ("Step 'cmd /c rmdir ""{0}""'" -f $j.link) }
  Set-Content 'D:\sindhu_m2\scripts\pc\hub_undo.ps1' -Value ($head + $steps) -Encoding utf8
}
"junctions: $($jrows.Count), moves: $($mrows.Count)"
