@echo off
setlocal EnableExtensions
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
echo Build helper only. Nothing will be installed or changed.
echo This requires PyInstaller, PySide6, and pygame to already be available.
%PY% -c "import importlib.util, sys; missing=[m for m in ['PyInstaller','PySide6','pygame'] if importlib.util.find_spec(m) is None]; print('missing:', missing); sys.exit(1 if missing else 0)" || goto fail
%PY% -m PyInstaller --noconfirm --name RainProblem --windowed --collect-all PySide6 --collect-submodules rain_problem tools\windows_entry.py
pause
exit /b 0
:fail
echo Missing optional build dependencies. Nothing was installed or changed.
echo Run optional_install_developer_editable.bat only if you deliberately want to prepare a build environment.
pause
exit /b 1
