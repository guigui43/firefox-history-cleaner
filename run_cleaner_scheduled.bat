@echo off
REM Firefox History Cleaner - Scheduled Task Version
REM Runs silently with only toast notification

cd /d "%~dp0"
python src\firefox_history_cleaner.py >nul 2>&1
exit /b 0
