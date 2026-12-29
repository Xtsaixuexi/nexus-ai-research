@echo off
setlocal
cd /d "%~dp0"
python -B -X utf8 "radar\bge_live.py"
if errorlevel 1 pause
