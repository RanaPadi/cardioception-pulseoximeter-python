@echo off
setlocal

:: --- Path to your virtual environment ---
set "VENV_PATH=.\cardioception_venv"

:: --- Check that the venv exists ---
if not exist "%VENV_PATH%\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found at %VENV_PATH%.
    echo Please create it and install requirements.
    pause
    exit /b 1
)

:: --- Activate the virtual environment ---
echo Activating virtual environment...
call "%VENV_PATH%\Scripts\activate.bat"

:: --- Prompt user for threshold ---
set /p "THRESHOLD=Enter BPM threshold for false feedback: "
echo.

:: --- Run the false feedback script with the given threshold ---
echo Running: python false_feedback.py --threshold %THRESHOLD%
python false_feedback.py --threshold %THRESHOLD%
set "EXIT_CODE=%ERRORLEVEL%"

:: --- Deactivate the virtual environment ---
echo.
echo Deactivating virtual environment...
call "%VENV_PATH%\Scripts\deactivate.bat"

:: --- Report result and pause ---
if %EXIT_CODE% neq 0 (
    echo.
    echo SCRIPT EXITED WITH ERROR CODE %EXIT_CODE%.
) else (
    echo.
    echo SCRIPT COMPLETED SUCCESSFULLY.
)
pause
exit /b %EXIT_CODE%
