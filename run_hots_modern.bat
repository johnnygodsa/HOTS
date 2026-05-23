@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py hots_modern.py
    exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python hots_modern.py
    exit /b %ERRORLEVEL%
)

echo Python was not found. Install Python 3.10+ and run: pip install -r requirements.txt
pause
exit /b 1
