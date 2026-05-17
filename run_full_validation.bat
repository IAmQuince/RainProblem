@echo off
setlocal EnableExtensions
cd /d "%~dp0"
where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (set "PY=py -3") else (set "PY=python")
set "PYTHONPATH=%CD%\src;%PYTHONPATH%"
echo Running validation only. This script does not install or change anything.
%PY% tools\structure_audit.py || goto fail
%PY% tools\dependency_audit.py || goto fail
%PY% tools\launcher_policy_audit.py || goto fail
%PY% tools\feature_inventory_check.py || goto fail
%PY% tools\run_headless_smoke.py --frames 300 || goto fail
%PY% -m pytest || goto fail
echo Validation passed.
pause
exit /b 0
:fail
echo Validation failed. Nothing was installed or changed.
pause
exit /b 1
