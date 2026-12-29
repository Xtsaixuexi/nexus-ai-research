@echo off
setlocal
pushd "%~dp0"
chcp 65001 >nul
set "exe=python"
where python >nul 2>&1
if errorlevel 1 set "exe=py -3"
%exe% -B -X utf8 radar\front_topics.py
if errorlevel 1 goto failed
%exe% -B -X utf8 radar\front.py --topics --open
if errorlevel 1 goto failed
popd
exit /b 0
:failed
popd
pause
exit /b 1
