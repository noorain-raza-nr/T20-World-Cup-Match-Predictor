@echo off
echo ========================================
echo T20 Cricket Predictor - Starting App
echo ========================================

echo Activating virtual environment...
call cricket_env\Scripts\activate.bat

echo Starting Streamlit app...
echo App will open in your browser at: http://localhost:8501
echo Press Ctrl+C to stop the app
echo.

streamlit run main.py

pause