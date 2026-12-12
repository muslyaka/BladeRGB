@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Please run Start BladeRGB.bat first.
    pause
    exit /b 1
)
(
    ".venv\Scripts\python.exe" update_blade.py
    if errorlevel 1 (
        echo Update stopped. Check the message above.
        pause
        exit /b 1
    )
    exit /b 0
)
