@echo off
setlocal
cd /d "%~dp0" || exit /b 1

py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>nul
if errorlevel 1 (
  echo Sonora needs Python 3.11 or later with the Python launcher.
  echo Install Python with: winget install -e --id Python.Python.3.12
  goto failed
)

where mpv.exe >nul 2>nul
if errorlevel 1 (
  echo Install an MPV build from https://mpv.io/installation/ and add its folder to PATH.
  echo Open a new Windows Terminal and run install.bat again.
  goto failed
)

where ffmpeg.exe >nul 2>nul
if errorlevel 1 (
  where winget.exe >nul 2>nul
  if errorlevel 1 (
    echo Install FFmpeg from https://ffmpeg.org/download.html and add its folder to PATH.
    goto failed
  )
  winget install -e --id Gyan.FFmpeg --source winget --accept-source-agreements --accept-package-agreements
  if errorlevel 1 goto failed
)

py -3 -m venv .venv || goto failed
".venv\Scripts\python.exe" -m pip install -U -r requirements.txt || goto failed
".venv\Scripts\python.exe" sonora.py --version || goto failed

echo Open a new Windows Terminal in this folder and run sonora.bat.
pause
exit /b 0

:failed
echo Sonora installation did not complete.
pause
exit /b 1
