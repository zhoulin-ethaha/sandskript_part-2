@echo off
REM -- Sybil Capture 2 Robot launcher -----------------------------------------
REM Double-click this file to start the pipeline (main.py).
REM
REM RUN_MODE at the top of main.py decides what this does:
REM   "autonomous" -- listen on the capture port forever (the normal mode)
REM   "single"     -- process one capture and exit
REM
REM SAFETY: MODE at the top of 304_send_to_robot.py is the ONLY gate between a
REM capture and a real robot move. This launcher does not change it.

set PYTHONUTF8=1
chcp 65001 >nul

REM Move to the folder this script lives in, so it works from anywhere.
cd /d "%~dp0"

echo Starting Sybil Capture 2 Robot...
echo (ZeroMQ capture port 5557, tile port 5558 -- see network_config.py)
echo.

REM This repo's OWN conda environment, so it does not depend on any other
REM repo's env being present. Recreate it anywhere with:
REM     conda env create -f env_compas_rrc.yml
REM
REM _env.bat searches the usual Miniconda/Anaconda locations for "compas_rrc",
REM then falls back to "sandskript" (Lin's env, which also has everything this
REM repo needs). Set CONDA_PY yourself before running this to override.
call "%~dp0_env.bat"

if defined CONDA_PY (
    "%CONDA_PY%" main.py
) else (
    echo ERROR: could not find a conda env python for this repo.
    echo Searched for the "compas_rrc" and "sandskript" envs under
    echo   %USERPROFILE%\miniconda3\envs, %USERPROFILE%\anaconda3\envs,
    echo   %LOCALAPPDATA%\miniconda3\envs and C:\ProgramData\.
    echo.
    echo Create it with:  conda env create -f env_compas_rrc.yml
    echo Or point at it directly:
    echo   set "CONDA_PY=X:\path\to\envs\compas_rrc\python.exe"
    echo   run.bat
)

REM Keep the window open after the program exits so any error stays visible.
echo.
echo Program stopped. Press any key to close this window.
pause >nul
