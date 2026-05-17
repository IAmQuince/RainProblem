@echo off
setlocal EnableExtensions
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
echo Running headless smoke only. This script does not install or change anything.
%PY% tools\run_headless_smoke.py --frames 300
pause
