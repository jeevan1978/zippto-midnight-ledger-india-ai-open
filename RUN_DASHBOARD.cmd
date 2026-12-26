@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv || (
        echo Python 3.12 is required. Install it from python.org and rerun.
        pause
        exit /b 1
    )
)
".venv\Scripts\python.exe" -m pip install -r dashboard\requirements.txt || (
    echo Dependency installation failed. Check your Internet connection.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -m streamlit run app.py
pause
