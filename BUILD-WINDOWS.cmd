@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Developer setup is missing. See docs\04-DEVELOPER-SETUP.md.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -B -m tools.build_windows all
set "result=%errorlevel%"
if not "%result%"=="0" echo BUILD FAILED. Read the first error above.
pause
exit /b %result%
