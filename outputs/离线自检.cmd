@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
where python >nul 2>&1
if errorlevel 1 (
  py -3 -B -X utf8 radar\verify.py
) else (
  python -B -X utf8 radar\verify.py
)
set "res=%ERRORLEVEL%"
if /I not "%~1"=="--check" pause
popd
endlocal & exit /b %res%
