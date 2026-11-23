# Mobile P2: full Python suite + flutter test on the mobile2/main worktree. Usage: m2_tests.ps1 <label>  (writes D:\sindhu_m2_<label>.txt)
param([string]$label = "run")
$out = "D:\sindhu_m2_$label.txt"
Set-Location D:\sindhu_m2
& D:\sindhu_venv_stable\Scripts\python.exe -m pytest -q -p no:cacheprovider --tb=short -W ignore *> $out
"PYTEST EXIT $LASTEXITCODE" | Out-File -Append $out
$env:Path = "D:\dev\flutter\bin;D:\dev\jdk17\bin;$env:Path"; $env:PUB_CACHE = "D:\dev\pub-cache"
Set-Location D:\sindhu_m2\mobile
& flutter test *>> $out
"FLUTTER EXIT $LASTEXITCODE" | Out-File -Append $out
"ALL DONE" | Out-File -Append $out
