# NX N5.3 - FOR THE OWNER ONLY. Registers a nightly Task Scheduler job (03:30) that runs scripts\pc\db_backup.py backup.
# Prereq (once): create %USERPROFILE%\.sindhu\db.env with the line  DATABASE_URL=<Supabase connection string>  (never paste it in chat).
# This only creates a scheduled task for the current user (no admin rights, no security settings). Remove it later with:
#   Unregister-Task -TaskName "SINDHU nightly DB backup"   (PowerShell:  Unregister-ScheduledTask -TaskName "SINDHU nightly DB backup" -Confirm:$false)
$py = "D:\sindhu_venv_stable\Scripts\python.exe"
$script = "D:\sindhu_m2\scripts\pc\db_backup.py"
$action = New-ScheduledTaskAction -Execute $py -Argument "`"$script`" backup" -WorkingDirectory "D:\sindhu_m2"
$trigger = New-ScheduledTaskTrigger -Daily -At 3:30am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries
Register-ScheduledTask -TaskName "SINDHU nightly DB backup" -Action $action -Trigger $trigger -Settings $settings -Description "Encrypted logical backup of the Supabase DB into D:\SINDHU_HUB\5_Backups\db_nightly (never committed/sent)" -Force | Out-Null
Write-Output "Registered. Test now:  $py $script backup"
