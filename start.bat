@echo off
REM Démarrage de l'API CSV (Windows)

setlocal enabledelayedexpansion

echo.
echo =========================================
echo    API CSV - Demarrage
echo =========================================
echo.

REM Vérifier Python
python --version >nul 2>&1
if errorlevel 1 (
    color 0C
    echo ERREUR: Python n'est pas installe ou pas dans le PATH
    echo.
    echo Telecharger depuis: https://www.python.org/downloads/
    echo IMPORTANT: Cochez "Add Python to PATH" a l'installation
    echo.
    color 07
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo Python %PYTHON_VERSION% detecte

echo.
echo Verification des dependances...
python -c "import fastapi, uvicorn, pandas, pydantic" >nul 2>&1
if errorlevel 1 (
    echo Installation des dependances...
    python -m pip install --upgrade pip >nul 2>&1
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        color 0C
        echo ERREUR lors de l'installation
        color 07
        pause
        exit /b 1
    )
)

echo OK Dependances ok
echo.
echo Demarrage de l'API...
echo.
echo Documentation: http://127.0.0.1:8000/docs
echo.

python main.py

pause