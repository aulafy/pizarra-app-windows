@echo off
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
if not exist ".venv\windows-ready" (
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File "windows\install.ps1"
  if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" windows\launcher.py
if not errorlevel 1 exit /b 0
:failed
echo Pizarra no pudo iniciarse. Revisa el mensaje anterior.
pause
exit /b 1
