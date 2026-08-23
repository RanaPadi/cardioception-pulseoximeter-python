@echo off
setlocal

:: Path to your virtual environment
set "VENV_PATH=.\cardioception_venv"

:: 1) Check venv exists
if not exist "%VENV_PATH%\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found at %VENV_PATH%.
    echo Please create it and install requirements.
    pause
    exit /b 1
)

:: 2) Activate venv
echo Activating virtual environment...
call "%VENV_PATH%\Scripts\activate.bat"

:: 3) Run the script
echo Running correct_feedback.py...
python correct_feedback.py
set "EXIT_CODE=%ERRORLEVEL%"

:: 4) Deactivate venv
echo Deactivating virtual environment...
call "%VENV_PATH%\Scripts\deactivate.bat"

:: 5) Show result and pause
if %EXIT_CODE% neq 0 (
    echo.
    echo SCRIPT EXITED WITH ERROR CODE %EXIT_CODE%.
) else (
    echo.
    echo SCRIPT COMPLETED SUCCESSFULLY.
)
pause
exit /b %EXIT_CODE%
