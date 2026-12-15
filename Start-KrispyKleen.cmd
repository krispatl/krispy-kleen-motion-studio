@echo off
cd /d "%~dp0"
if exist "runtime-path.txt" (
  set /p JERU_PYTHON=<runtime-path.txt
  goto external
)
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" launch.py
) else (
  echo Run Setup-Windows.ps1 first. Python 3.11 is required.
  pause
)
exit /b
:external
"%JERU_PYTHON%" launch.py
