# Mobile P1: full test suite on the unchanged deploy worktree (baseline "before"), output to D:\sindhu_m1_baseline.txt
Set-Location D:\sindhu_h1
& D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider --tb=line -W ignore *> D:\sindhu_m1_baseline.txt
"BASELINE DONE" | Out-File -Append D:\sindhu_m1_baseline.txt
