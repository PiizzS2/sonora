@echo off
setlocal
cd /d "%~dp0" || exit /b 1

set "SONORA_PYTHON=py -3"
py -3 -c "import sys; sys.exit(min(sys.version_info[:2], (3, 11)) != (3, 11))" >nul 2>nul
if errorlevel 1 (
  python -c "import sys; sys.exit(min(sys.version_info[:2], (3, 11)) != (3, 11))" >nul 2>nul
  if errorlevel 1 (
    echo Sonora needs Python 3.11 or later.
    echo Install Python with: winget install -e --id Python.Python.3.12
    goto failed
  )
  set "SONORA_PYTHON=python"
)

%SONORA_PYTHON% "%~dp0windows_tools.py" || goto failed

%SONORA_PYTHON% -m venv .venv || goto failed
".venv\Scripts\python.exe" -m pip install -U -r requirements.txt || goto failed
".venv\Scripts\python.exe" sonora.py --version || goto failed

echo Run sonora.bat from this folder.
pause
exit /b 0

:failed
echo Sonora installation did not complete.
pause
exit /b 1
