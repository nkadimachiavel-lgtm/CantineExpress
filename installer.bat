@echo off
rem Installe tout ce qu'il faut pour travailler. A lancer une seule fois.
cd /d "%~dp0"
rem On cherche Python, puis celui d'Anaconda s'il n'est pas dans le PATH.
set "PY=python"
python --version >nul 2>nul
if errorlevel 1 set "PY=%USERPROFILE%\anaconda3\python.exe"
"%PY%" --version >nul 2>nul
if errorlevel 1 (
  echo Python est introuvable. Installe-le depuis python.org, puis recommence.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" "%PY%" -m venv .venv
if errorlevel 1 goto erreur
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto erreur
".venv\Scripts\python.exe" manage.py migrate
if errorlevel 1 goto erreur
".venv\Scripts\python.exe" manage.py creer_demo
if errorlevel 1 goto erreur
echo.
echo C'est pret. Lance maintenant lancer.bat
pause
exit /b 0
:erreur
echo.
echo Une etape a echoue. Lis le message au-dessus.
pause
exit /b 1
