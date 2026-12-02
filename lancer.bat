@echo off
rem ============================================================================
rem  simu2027, comparateur des programmes - lanceur Windows
rem  Double-cliquer sur ce fichier. Premiere fois : installe un environnement
rem  Python local (dossier .venv) et les bibliotheques necessaires.
rem ============================================================================
setlocal EnableExtensions
chcp 65001 >nul
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"

rem --- 1. Trouver Python (3.10 ou plus) ---------------------------------------
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (
    where python >nul 2>nul && set "PY=python"
)
if not defined PY (
    echo.
    echo Python n'est pas installe.
    echo Installez-le depuis https://www.python.org/downloads/ ^(cochez " Add python.exe to PATH "^),
    echo puis relancez ce fichier.
    echo.
    pause
    exit /b 1
)

rem --- 2. Environnement local .venv (une seule fois) --------------------------
if not exist ".venv\Scripts\python.exe" (
    echo Premiere utilisation : creation de l'environnement Python local...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo Echec de la creation de l'environnement. Verifiez votre installation de Python.
        pause
        exit /b 1
    )
    echo Installation des bibliotheques ^(quelques minutes^)...
    ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Echec de l'installation des bibliotheques ^(connexion internet ?^).
        pause
        exit /b 1
    )
)
set "VPY=.venv\Scripts\python.exe"

rem --- 3. Menu ----------------------------------------------------------------
:menu
cls
echo ============================================================
echo   simu2027 - que voulez-vous lancer ?
echo ============================================================
echo.
echo   1. Un programme contre le statu quo               (~30 s)
echo   2. Comparateur : recalculer les sorties et la page (~2 min)
echo   3. Incertitude : Monte Carlo, 600 tirages         (~2 h)
echo   4. Verifier le moteur : lancer les tests          (~10 min)
echo   5. Ouvrir la page du comparateur (sans recalcul)
echo   6. Installer OpenFisca (facultatif : micro des menages ;
echo      gros telechargement)
echo   0. Quitter
echo.
set "CHOIX="
set /p CHOIX="Votre choix : "

if "%CHOIX%"=="1" goto programme
if "%CHOIX%"=="2" goto comparateur
if "%CHOIX%"=="3" goto incertitude
if "%CHOIX%"=="4" goto tests
if "%CHOIX%"=="5" goto ouvrir
if "%CHOIX%"=="6" goto openfisca
if "%CHOIX%"=="0" exit /b 0
goto menu

:programme
set "PROG="
set /p PROG="Programme (attal, melenchon, le_pen...) : "
"%VPY%" -m moteur.noyau %PROG%
goto fin

:comparateur
echo [1/2] Sorties du comparateur...
"%VPY%" -m outils.export_comparaison || goto erreur
echo [2/2] Page du comparateur...
"%VPY%" -m outils.page_comparateur || goto erreur
goto ouvrir

:incertitude
"%VPY%" -m moteur.incertitude 600 || goto erreur
"%VPY%" -m outils.export_incertitude || goto erreur
goto fin

:tests
"%VPY%" -m pytest -q
goto fin

:ouvrir
if exist "sorties\comparateur.html" (
    start "" "sorties\comparateur.html"
) else (
    echo Pas encore de page du comparateur : lancez le choix 2.
)
goto fin

:openfisca
"%VPY%" -m pip install "openfisca-france>=176"
goto fin

:erreur
echo.
echo *** Une etape a echoue : voir le message ci-dessus. ***

:fin
echo.
pause
goto menu
