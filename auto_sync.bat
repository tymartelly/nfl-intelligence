
@echo off

cd /d "%~dp0"

".venv\Scripts\python.exe" sync_all.py

exit /b %errorlevel%
