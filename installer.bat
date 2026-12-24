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

rem Si la connexion coupe, on recommence, jusqu'a 8 fois.
rem Les fichiers deja telecharges en entier ne sont pas repris a zero.
set ESSAI=0
:telecharger
set /a ESSAI+=1
echo Installation des outils, essai %ESSAI% sur 8...
".venv\Scripts\python.exe" -m pip install --timeout 60 --retries 10 -r requirements.txt
if not errorlevel 1 goto base
if %ESSAI% GEQ 8 goto erreur
echo La connexion a coupe. Nouvel essai dans 15 secondes.
timeout /t 15 /nobreak >nul
goto telecharger

:base
rem On cree la base de donnees, puis les donnees d'essai.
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
