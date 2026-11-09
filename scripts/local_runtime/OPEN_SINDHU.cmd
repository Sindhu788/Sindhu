@echo off
title SINDHU launcher
echo Starting SINDHU... (about 30 seconds, please wait)
"D:\sindhu_venv_stable\Scripts\python.exe" D:\sindhu_runtime\launch_detached.py --wait
if errorlevel 1 (
  echo.
  echo SINDHU did not start. See D:\sindhu_runtime\supervisor.log
  pause
  exit /b 1
)
explorer http://127.0.0.1:8420
exit /b 0
