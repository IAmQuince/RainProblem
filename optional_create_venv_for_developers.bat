@echo off
setlocal EnableExtensions
cd /d "%~dp0"
echo Optional Rain Problem developer virtual environment creator
echo ----------------------------------------------------------
echo This script WILL create .venv and install developer dependencies inside it.
echo It may download packages from the internet using pip.
echo It does NOT run automatically from any launcher.
echo.
echo Close this window now if you do not want that.
pause
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
%PY% -m venv .venv || goto fail
call .venv\Scripts\activate.bat || goto fail
python -m pip install -e ".[gui,graphics,dev,packaging]" || goto fail
echo Optional developer virtual environment prepared.
pause
exit /b 0
:fail
echo Optional developer virtual environment setup failed.
pause
exit /b 1
