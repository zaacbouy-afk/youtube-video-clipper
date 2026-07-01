@echo off
REM Run ONE clipping cycle (process one video, start to finish).
REM Double-click this after setup.bat has finished.
setlocal
cd /d "%~dp0"

REM This step needs an AI coding CLI to do the editorial judgment. This script
REM assumes Claude Code (the `claude` command). If you use a different one,
REM edit run_cycle.ps1 to call it instead.
REM  link: install Claude Code -> put your AI CLI's install page here
where claude >nul 2>&1
if errorlevel 1 (
    echo.
    echo  Could not find the "claude" command.
    echo  Install an AI coding CLI first ^(see README.md^), then run this again.
    echo.
    pause
    exit /b 1
)

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0run_cycle.ps1"

echo.
echo Cycle finished. Your clips are in the output folder.
echo Details of what happened are in STATUS.md and the logs folder.
pause
