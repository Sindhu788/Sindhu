@echo off
rem SINDHU local web app - SAFE MODE (pages and manual backtests only; no paper engine, no schedulers, no Telegram).
rem Installed copy: D:\sindhu_runtime\start_local.cmd (this file is the version kept in git).
rem The launcher prints progress, opens the browser when the app answers and explains failures in plain words.
rem The local app always uses the local SQLite file (a DATABASE_URL on this computer is ignored).
title SINDHU local
if not exist D:\sindhu_venv_stable\Scripts\python.exe (
  echo SINDHU did NOT start: the Python folder D:\sindhu_venv_stable is missing. See docs\RUNBOOK.md, local start.
  pause
  exit /b 1
)
D:\sindhu_venv_stable\Scripts\python.exe D:\sindhu_clean\tools\start_local.py %*
if errorlevel 1 pause
