@echo off
REM One-click setup for Windows. Double-click this file, or run it from a
REM Command Prompt. It installs everything the pipeline needs.
setlocal
cd /d "%~dp0"

echo ============================================
echo   Clip Pipeline - setup
echo ============================================
echo.

REM --- 1. Python -----------------------------------------------------------
REM The pipeline needs Python. If it's missing we install it via winget, but
REM PATH only updates in a NEW window, so we ask the user to re-run setup then.
where python >nul 2>&1
if errorlevel 1 (
    echo Python not found. Installing it...
    winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements
    echo.
    echo Python installed. Please CLOSE this window, open a new one, and run
    echo setup.bat again so Python is picked up.
    pause
    exit /b 0
)

REM --- 2. Virtual environment + Python packages ----------------------------
echo Creating virtual environment (.venv) ...
python -m venv .venv
echo Installing Python packages (this can take a few minutes the first time)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt

REM --- 3. External tools: ffmpeg + yt-dlp ----------------------------------
REM These are separate programs (not Python packages). Install via winget if
REM they aren't already on the system.
where ffmpeg >nul 2>&1
if errorlevel 1 (
    echo Installing ffmpeg...
    winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
) else (
    echo ffmpeg already installed - skipping.
)

where yt-dlp >nul 2>&1
if errorlevel 1 (
    echo Installing yt-dlp...
    winget install -e --id yt-dlp.yt-dlp --accept-source-agreements --accept-package-agreements
) else (
    echo yt-dlp already installed - skipping.
)

REM --- 4. Your search topics ----------------------------------------------
REM topics.txt is your personal list of what to search for. Seed it from the
REM example on first run so there's something to edit.
if not exist topics.txt (
    copy topics.example.txt topics.txt >nul
    echo Created topics.txt - open it and put in what you want clipped.
)

echo.
echo ============================================
echo   Setup done.
echo ============================================
echo.
echo NEXT STEPS:
echo   1. Open topics.txt and replace the examples with your own search terms.
echo   2. If anything was just installed above, CLOSE this window and open a
echo      new one so the new programs are found.
echo   3. See README.md for how to start clipping.
echo.
pause
