@echo off
chcp 65001 >nul
echo ========================================
echo Hermes Entry Point Fix
echo ========================================
echo.
echo This script fixes a failed "hermes update" where the running
echo hermes.exe prevented the new version from being installed.
echo.
echo Close ALL Hermes instances before continuing!
echo.
pause

cd /d D:\Hermes\hermes-agent
echo.
echo Running: uv pip install -e .
.venv\Scripts\python.exe -m uv pip install -e .
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo uv failed, trying pip fallback...
    .venv\Scripts\python.exe -m pip install -e . --no-deps
)

echo.
echo ========================================
echo Done! You can now restart Hermes.
echo You can delete this script: D:\Hermes\fix_hermes_exe.bat
echo ========================================
pause
