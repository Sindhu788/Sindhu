# FD Phase 2.0: rebuild the hub skeleton and COPY the old hub's real files back from the Recycle Bin.
# Never deletes anything. Never copies through junctions (only named files / two named folders via robocopy /XJ).
# Usage: powershell -File scripts\fd\hub_restore.ps1            (does it)
$ErrorActionPreference = 'Stop'
$Hub = 'D:\SINDHU_HUB'
$Bin = 'D:\$RECYCLE.BIN\S-1-5-21-4145656256-3565577232-2314418790-1001\$RYEU2MA'
if (-not (Test-Path -LiteralPath $Bin)) { throw "Recycle Bin copy of the old hub not found: $Bin" }

$groups = '01_Main_Code','02_Worktrees','03_App_Releases','04_Keys_PRIVATE','05_Market_Data','06_Research_Runs','07_Backups','08_Book','09_Reports_and_Docs','10_Python_Environments','11_Caches_and_Temp','12_Old_Tests_and_Experiments','_outbox'
foreach ($g in $groups) { New-Item -ItemType Directory -Force -Path (Join-Path $Hub $g) | Out-Null }
New-Item -ItemType Directory -Force -Path "$Hub\08_Book\cover" | Out-Null
New-Item -ItemType Directory -Force -Path "$Hub\09_Reports_and_Docs\run_logs" | Out-Null

function Copy-Safe($from, $to) {
    if (-not (Test-Path -LiteralPath $from)) { "missing $from"; return }
    if (Test-Path -LiteralPath $to) { "kept (exists) $to"; return }
    Copy-Item -LiteralPath $from -Destination $to
    "copied $to"
}
# outbox files (top level only)
Get-ChildItem -LiteralPath "$Bin\_outbox" -Force -File | ForEach-Object { Copy-Safe $_.FullName (Join-Path "$Hub\_outbox" $_.Name) }
# logs from 9_Archive (files only) -> 09_Reports_and_Docs\run_logs
Get-ChildItem -LiteralPath "$Bin\9_Archive" -Force -File | ForEach-Object { Copy-Safe $_.FullName (Join-Path "$Hub\09_Reports_and_Docs\run_logs" $_.Name) }
Copy-Safe "$Bin\dev_server_check.log" "$Hub\09_Reports_and_Docs\run_logs\dev_server_check.log"
# the two archived test-run folders -> 12_Old_Tests_and_Experiments (robocopy: no junction following, no purge)
foreach ($n in 'sindhu_m_run', 'sindhu_school_run_smoke') {
    $dst = "$Hub\12_Old_Tests_and_Experiments\$n"
    if (Test-Path -LiteralPath $dst) { "kept (exists) $dst"; continue }
    robocopy "$Bin\9_Archive\$n" $dst /E /XJ /COPY:DAT /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed for $n ($LASTEXITCODE)" }
    "copied $dst"
}
# book PDF
Copy-Safe "$Bin\6_Book\SINDHU_Book_v1.pdf" "$Hub\08_Book\SINDHU_Book_v1.pdf"
"done"
