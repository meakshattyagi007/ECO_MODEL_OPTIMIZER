@echo off
title EcoModel Optimizer - Engine Startup
echo ===================================================
echo   ECOMODEL OPTIMIZER - HARDWARE ACCELERATION ENGINE
echo ===================================================
echo.

REM Check Python installation
where python >nul 2>nul
if errorlevel 1 goto NO_PYTHON

REM Set up virtual environment if not already existing
if exist venv goto ACTIVATE
echo Creating virtual environment (venv)...
python -m venv venv
if errorlevel 1 goto VENV_ERROR

:ACTIVATE
echo Activating virtual environment...
call venv\Scripts\activate

REM Install dependencies
echo Installing dependencies (fastapi, uvicorn, numpy)...
python -m pip install --upgrade pip
pip install fastapi uvicorn numpy
if errorlevel 1 goto DEP_ERROR

echo.
echo ===================================================
echo   LAUNCHING ENGINE ON http://127.0.0.1:8000
echo ===================================================
echo.
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
goto END

:NO_PYTHON
echo [ERROR] Python is not installed or not in PATH.
echo Please install Python and try again.
pause
exit /b 1

:VENV_ERROR
echo [ERROR] Failed to create virtual environment.
pause
exit /b 1

:DEP_ERROR
echo [ERROR] Dependency installation failed.
pause
exit /b 1

:END
pause
