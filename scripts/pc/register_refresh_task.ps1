# GGM L4 - registers a PER-USER Windows Task Scheduler task "SINDHU research data refresh": daily 03:30 PKT (= 22:30 UTC the day before;
# the PC clock is PKT), low priority, only when the user is logged on (no stored password, no admin rights, no security setting changed).
#   Register:   powershell -NoProfile -File scripts\pc\register_refresh_task.ps1
#   Disable:    Disable-ScheduledTask -TaskName "SINDHU research data refresh"
#   Remove:     Unregister-ScheduledTask -TaskName "SINDHU research data refresh" -Confirm:$false
#   Check:      Get-ScheduledTask -TaskName "SINDHU research data refresh" | Get-ScheduledTaskInfo
$name = "SINDHU research data refresh"
$script = "D:\sindhu_m2\scripts\pc\refresh_market_data.ps1"
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$script`""
$trigger = New-ScheduledTaskTrigger -Daily -At "03:30"
$settings = New-ScheduledTaskSettingsSet -Priority 7 -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2) -DontStopIfGoingOnBatteries -AllowStartIfOnBatteries
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "SINDHU research-only daily data refresh (Bitstamp/Coinbase daily candles up to 2026-11-04). Paper/research only." -Force | Out-Null
Get-ScheduledTask -TaskName $name | Select-Object TaskName, State | Format-Table -AutoSize | Out-String
