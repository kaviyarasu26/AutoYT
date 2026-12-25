@echo off
cd /d "%~dp0"
if not exist private\telegram.json (
  echo Run Setup YT.cmd first.
  pause
  exit /b 1
)
echo YT is running. Keep this window open. Press Ctrl+C to stop.
.venv\Scripts\python.exe bot.py
if errorlevel 1 pause
