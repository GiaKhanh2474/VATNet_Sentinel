@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
  py -3 -B app.py
) else (
  python -B app.py
)
if errorlevel 1 (
  echo Check that Python 3.10 or later is installed. See START_HERE.md for help.
  pause
)
