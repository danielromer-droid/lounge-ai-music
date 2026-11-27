@echo off
cd /d "%~dp0"
echo.
echo === AI Lounge Music Maker ===
echo Describe the music you want (or just press Enter for the default chill lounge):
set "PROMPT="
set /p PROMPT="> "
set "SECS="
set /p SECS="Length in seconds (max 30, Enter = 30): "
if "%SECS%"=="" set SECS=30
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyyMMdd_HHmmss"') do set STAMP=%%i
set "OUT=track_%STAMP%.wav"
echo.
echo Generating %OUT% ... this takes about 7-8 minutes on this PC. Please wait.
if "%PROMPT%"=="" (
  ".venv\Scripts\python.exe" generate_lounge.py --seconds %SECS% --out "%OUT%"
) else (
  ".venv\Scripts\python.exe" generate_lounge.py --prompt "%PROMPT%" --seconds %SECS% --out "%OUT%"
)
echo.
if exist "%OUT%" (
  echo Done! Playing %OUT%
  start "" "%OUT%"
) else (
  echo Something went wrong - see the messages above.
)
pause
