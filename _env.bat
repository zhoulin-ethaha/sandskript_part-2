@echo off
REM -- Conda environment resolver --------------------------------------------
REM Called by run.bat. Sets CONDA_PY to this machine's "compas_rrc" env
REM python, or leaves it empty if it cannot find one.
REM
REM WHY THIS FILE EXISTS: run.bat used to hardcode one absolute path
REM (C:\Users\linfo\miniconda3\...), which works on exactly one machine.
REM The search order below covers the usual Miniconda/Anaconda install
REM locations, so a fresh clone normally needs no edit at all.
REM
REM FALLBACK: the "sandskript" env used by the tracking/projecting repo also
REM has every dependency this repo needs (compas, compas_rrc, roslibpy, zmq,
REM compas_viewer), so it is tried second. Running both repos out of one env
REM is supported -- this repo just keeps its own so it does not depend on
REM that one existing.
REM
REM To force a specific interpreter, set CONDA_PY before calling run.bat:
REM     set "CONDA_PY=D:\envs\compas_rrc\python.exe"
REM     run.bat

REM 1. Already set by the caller (and real) -- respect it.
if defined CONDA_PY if exist "%CONDA_PY%" goto :found

call :search compas_rrc
if defined CONDA_PY goto :found

REM 2. Fall back to the tracking repo's env, which also satisfies this repo.
call :search sandskript
if defined CONDA_PY goto :found

set "CONDA_PY="
exit /b 1

:search
call :try "%USERPROFILE%\miniconda3\envs\%1\python.exe"
call :try "%USERPROFILE%\anaconda3\envs\%1\python.exe"
call :try "%LOCALAPPDATA%\miniconda3\envs\%1\python.exe"
call :try "%LOCALAPPDATA%\Continuum\miniconda3\envs\%1\python.exe"
call :try "C:\ProgramData\miniconda3\envs\%1\python.exe"
call :try "C:\ProgramData\Anaconda3\envs\%1\python.exe"
if defined CONDA_PY exit /b 0
for /f "delims=" %%P in ('conda run -n %1 python -c "import sys; print(sys.executable)" 2^>nul') do (
    call :try "%%P"
)
exit /b 0

:try
if not defined CONDA_PY if exist %1 set "CONDA_PY=%~1"
exit /b 0

:found
exit /b 0
