@echo off
setlocal
pushd "%~dp0" || exit /b 1
chcp 65001 >nul
where python >nul 2>&1
if errorlevel 1 (
  py -3 -B -X utf8 "radar\bge_live.py" --front
) else (
  python -B -X utf8 "radar\bge_live.py" --front
)
set "res=%ERRORLEVEL%"
popd
if not "%res%"=="0" pause
endlocal & exit /b %res%
