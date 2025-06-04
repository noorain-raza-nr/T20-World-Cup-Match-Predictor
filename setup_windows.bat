@echo off
echo ========================================
echo T20 Cricket Predictor - Windows Setup
echo ========================================

echo.
echo Step 1: Creating virtual environment...
python -m venv cricket_env
if %errorlevel% neq 0 (
    echo ERROR: Failed to create virtual environment
    echo Please ensure Python 3.11+ is installed
    pause
    exit /b 1
)

echo.
echo Step 2: Activating virtual environment...
call cricket_env\Scripts\activate.bat

echo.
echo Step 3: Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Step 4: Installing dependencies...
pip install -r dependencies.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo Trying alternative installation...
    pip install streamlit pandas numpy scikit-learn matplotlib seaborn plotly requests xgboost pytz pyyaml schedule tqdm
)

echo.
echo Step 5: Testing Streamlit installation...
streamlit --version

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo To run the app:
echo 1. Open command prompt in this folder
echo 2. Run: cricket_env\Scripts\activate
echo 3. Run: streamlit run main.py
echo.
echo Or simply run: run_app.bat
echo.
pause