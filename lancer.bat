@echo off
rem Demarre le site sur cet ordinateur. Pour l'arreter : Ctrl + C.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Lance d'abord installer.bat
  pause
  exit /b 1
)
start "" http://127.0.0.1:8000
".venv\Scripts\python.exe" manage.py runserver
pause
