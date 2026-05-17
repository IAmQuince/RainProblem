@echo off
setlocal EnableExtensions
cd /d "%~dp0"
echo Optional Rain Problem developer installer
echo -----------------------------------------
echo This script WILL modify your selected Python environment.
echo It may download packages from the internet using pip.
echo It does NOT run automatically from any launcher.
echo.
echo Close this window now if you do not want that.
pause
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
%PY% -m pip install -e ".[gui,graphics,dev,packaging]"
pause
