@echo off
cd /d "%~dp0"
python app.py --gui
if errorlevel 1 pause
