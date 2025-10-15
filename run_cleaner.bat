@echo off
REM Firefox History Cleaner - Manual Launch

cd /d "%~dp0"

:start
cls
echo ==========================================
echo   Firefox History Cleaner
echo ==========================================
echo.
echo 1. Dry run (preview only)
echo 2. Clean history (live mode)
echo 3. Debug mode (dry run with details)
echo 4. Exit
echo.

set /p choice="Choice (1-4): "

if "%choice%"=="1" (
    echo.
    python src\firefox_history_cleaner.py --dry-run
    echo.
    pause
    goto :start
)

if "%choice%"=="2" (
    echo.
    echo WARNING: This will delete Firefox history!
    set /p confirm="Continue? (y/N): "
    if /i "%confirm%"=="y" (
        python src\firefox_history_cleaner.py
    ) else (
        echo Cancelled.
    )
    echo.
    pause
    goto :start
)

if "%choice%"=="3" (
    echo.
    python src\firefox_history_cleaner.py --dry-run --debug
    echo.
    pause
    goto :start
)

if "%choice%"=="4" (
    exit /b 0
)

echo Invalid choice!
pause
goto :start