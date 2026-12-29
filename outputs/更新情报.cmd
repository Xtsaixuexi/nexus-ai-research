@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
set "launch=--open"
set "app=refresh.py"
if /I "%~1"=="--check" (
  set "app=verify.py"
  set "launch="
)
if /I "%~1"=="--no-open" set "launch="
where python >nul 2>&1
if errorlevel 1 (
  py -3 -B -X utf8 radar\%app% %launch%
) else (
  python -B -X utf8 radar\%app% %launch%
)
set "res=%ERRORLEVEL%"
if not "%res%"=="0" if defined launch pause
popd
endlocal & exit /b %res%
