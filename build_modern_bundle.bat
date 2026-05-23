@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py tools\make_modern_bundle.py
    exit /b %ERRORLEVEL%
)

where python >nul 2>nul
if %ERRORLEVEL%==0 (
    python tools\make_modern_bundle.py
    exit /b %ERRORLEVEL%
)

echo Python was not found. Install Python 3.10+ and try again.
pause
exit /b 1
