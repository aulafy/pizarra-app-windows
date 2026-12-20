@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set SETUP=0
if not exist ".venv\windows-ready" set SETUP=1
fc /b "windows\requirements.txt" ".venv\ready-requirements.txt" >nul 2>&1 || set SETUP=1
fc /b "windows\install.ps1" ".venv\ready-install.ps1" >nul 2>&1 || set SETUP=1
if "%SETUP%"=="1" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "windows\install.ps1"
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" windows\launcher.py
if not errorlevel 1 exit /b 0
:failed
echo Pizarra could not start. Check the message above.
pause
exit /b 1
