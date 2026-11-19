# Mobile P2: push the deploy worktree to codex/trading-intelligence, retrying while github.com is flaky. Never main.
Set-Location D:\sindhu_h1
for ($i = 1; $i -le 20; $i++) {
  & git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=60 push origin HEAD:codex/trading-intelligence
  if ($LASTEXITCODE -eq 0) { "PUSH OK on try $i" | Tee-Object -Append D:\sindhu_m2_push.txt; break }
  "push try $i failed" | Tee-Object -Append D:\sindhu_m2_push.txt
  Start-Sleep -Seconds 30
}
& git log --oneline -1 | Tee-Object -Append D:\sindhu_m2_push.txt
