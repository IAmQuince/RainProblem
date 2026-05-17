@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Rain Problem Classic Pygame
if not exist "runtime_data\logs" mkdir "runtime_data\logs" >nul 2>nul
set "LOG=runtime_data\logs\launcher_last_run.txt"
echo Rain Problem - classic Pygame launcher > "%LOG%"
echo Launched: %DATE% %TIME%>>"%LOG%"
echo Policy: inspect/report/launch only; no downloads, no pip, no venv.>>"%LOG%"

echo.
echo Rain Problem - classic Pygame launcher
echo --------------------------------------
echo This launcher does not install anything or modify Python.
echo It requires pygame to already be available.
echo.
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
%PY% -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('pygame') else 2)" >>"%LOG%" 2>&1
if errorlevel 1 (
  echo pygame is not available. Nothing was installed or changed.
  echo To install optional graphics dependencies, deliberately run optional_install_user_dependencies.bat.
  pause
  exit /b 2
)
%PY% -m rain_problem --gui pygame >>"%LOG%" 2>&1
if errorlevel 1 goto fail
exit /b 0
:fail
echo Classic Pygame launch failed. Nothing was installed or changed.
echo See %LOG%.
%PY% -m rain_problem --diagnostics
pause
exit /b 1
