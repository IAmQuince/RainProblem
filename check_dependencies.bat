@echo off
setlocal EnableExtensions
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
echo Checking dependencies only. This script does not install or change anything.
%PY% tools\check_dependencies.py
pause
