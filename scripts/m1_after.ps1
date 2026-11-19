# Mobile P1: full test suite on the mobile1/main worktree ("after"), output to D:\sindhu_m1_after.txt
Set-Location D:\sindhu_m1
& D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider --tb=short -W ignore *> D:\sindhu_m1_after.txt
"AFTER DONE" | Out-File -Append D:\sindhu_m1_after.txt
