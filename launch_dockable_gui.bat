@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Rain Problem Dockable GUI
if not exist "runtime_data\logs" mkdir "runtime_data\logs" >nul 2>nul
set "LOG=runtime_data\logs\launcher_last_run.txt"
echo Rain Problem - dockable GUI launcher > "%LOG%"
echo Launched: %DATE% %TIME%>>"%LOG%"
echo Policy: inspect/report/launch only; no downloads, no pip, no venv.>>"%LOG%"

echo.
echo Rain Problem - dockable GUI launcher
echo -------------------------------------
echo This launcher does not install anything or modify Python.
echo It requires PySide6 to already be available.
echo.
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
%PY% -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('PySide6') else 2)" >>"%LOG%" 2>&1
if errorlevel 1 (
  echo PySide6 is not available. Nothing was installed or changed.
  echo To install optional GUI dependencies, deliberately run optional_install_user_dependencies.bat.
  echo Or use launch_classic_pygame.bat if pygame is already installed.
  pause
  exit /b 2
)
%PY% -m rain_problem --gui qt >>"%LOG%" 2>&1
if errorlevel 1 goto fail
exit /b 0
:fail
echo Dockable GUI launch failed. Nothing was installed or changed.
echo See %LOG%.
%PY% -m rain_problem --diagnostics
pause
exit /b 1
