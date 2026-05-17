@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Rain Problem Launcher

if not exist "runtime_data\logs" mkdir "runtime_data\logs" >nul 2>nul
set "LOG=runtime_data\logs\launcher_last_run.txt"

echo Rain Problem - source-tree launcher > "%LOG%"
echo Launched: %DATE% %TIME%>>"%LOG%"
echo Package folder: %CD%>>"%LOG%"
echo Policy: inspect/report/launch only; no downloads, no pip, no venv.>>"%LOG%"

echo.
echo Rain Problem - one-click launcher
echo --------------------------------
echo This launcher does not install anything, does not create .venv,
echo and does not modify your Python environment.
echo.

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
  set "PY=py -3"
) else (
  set "PY=python"
)

echo Python selector: %PY%>>"%LOG%"
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
echo PYTHONPATH begins with: %CD%\src>>"%LOG%"

echo Checking optional dependencies...
%PY% tools\check_dependencies.py >>"%LOG%" 2>&1
if errorlevel 1 goto fail

echo Starting Rain Problem in automatic frontend mode...
echo Starting auto frontend...>>"%LOG%"
%PY% -m rain_problem --gui auto >>"%LOG%" 2>&1
if errorlevel 1 goto fail
exit /b 0

:fail
echo.
echo Launch failed. Nothing was installed or changed.
echo Details were written to %LOG%.
echo Running diagnostics now...
%PY% -m rain_problem --diagnostics
if errorlevel 1 echo Diagnostics could not complete. See %LOG%.
echo.
echo Copy runtime_data\logs\launcher_last_run.txt and the newest reports\diagnostic_report_*.txt back for review.
pause
exit /b 1
