# GGM L7 - D: free space check for the weekly report. Warns below 20 GB. Read-only.
$limitGB = 20
$d = Get-PSDrive D
$free = [math]::Round($d.Free / 1GB, 1)
$total = [math]::Round(($d.Used + $d.Free) / 1GB, 1)
if ($free -lt $limitGB) {
    Write-Output "WARN: D: free $free GB of $total GB (below $limitGB GB). Biggest folders: run  Get-ChildItem D:\ -Directory | ForEach-Object { ... }  (see docs/PC_STATE.md). Nothing is deleted automatically."
    exit 1
}
Write-Output "OK: D: free $free GB of $total GB (limit $limitGB GB)."
