@echo off
setlocal
if not exist "%~dp0.venv\Scripts\python.exe" (
  echo Run install.bat from the Sonora folder first.
  exit /b 1
)
"%~dp0.venv\Scripts\python.exe" "%~dp0sonora.py" %*
exit /b %errorlevel%
