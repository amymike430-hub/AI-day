@echo off
REM ============================================================
REM AI News Collector - Windows Task Scheduler Setup
REM Creates a scheduled task to run daily at 13:00 (1 PM)
REM ============================================================

echo.
echo ========================================
echo   AI News Collector - Task Setup
echo ========================================
echo.

REM Get the current directory (project root)
set "PROJECT_DIR=%~dp0"
set "PYTHON_PATH=python"
set "SCRIPT_PATH=%PROJECT_DIR%main.py"
set "TASK_NAME=AI-News-Collector"
set "SCHEDULE_TIME=13:00"

REM Check if running as administrator
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [WARNING] Not running as administrator.
    echo           Task may need admin privileges to create.
    echo           Trying anyway...
    echo.
)

REM Delete existing task if it exists
echo [1/3] Removing existing task (if any)...
schtasks /delete /tn "%TASK_NAME%" /f >nul 2>&1
if %errorLevel% equ 0 (
    echo       Existing task removed.
) else (
    echo       No existing task found.
)

REM Create the scheduled task
echo.
echo [2/3] Creating scheduled task...
echo       Task Name: %TASK_NAME%
echo       Schedule:  Daily at %SCHEDULE_TIME%
echo       Script:    %SCRIPT_PATH%
echo.

schtasks /create ^
    /tn "%TASK_NAME%" ^
    /tr "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\"" ^
    /sc daily ^
    /st %SCHEDULE_TIME% ^
    /f

if %errorLevel% equ 0 (
    echo.
    echo [3/3] Task created successfully!
    echo.
    echo ========================================
    echo   Setup Complete!
    echo ========================================
    echo.
    echo   The AI News Collector will run daily at %SCHEDULE_TIME%.
    echo.
    echo   To test now:     python main.py
    echo   To test (fast):  python main.py --test
    echo   To view tasks:   schtasks /query /tn "%TASK_NAME%"
    echo   To delete task:  schtasks /delete /tn "%TASK_NAME%" /f
    echo.
) else (
    echo.
    echo [ERROR] Failed to create task!
    echo         Try running this script as Administrator.
    echo.
)

pause
