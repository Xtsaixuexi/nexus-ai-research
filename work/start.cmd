@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
set "launch=--open"
if /I "%~1"=="--check" set "launch="
where python >nul 2>&1
if errorlevel 1 (
  py -3 -B -X utf8 radar\refresh.py %launch%
) else (
  python -B -X utf8 radar\refresh.py %launch%
)
set "res=%ERRORLEVEL%"
if not "%res%"=="0" if defined launch pause
popd
endlocal & exit /b %res%
