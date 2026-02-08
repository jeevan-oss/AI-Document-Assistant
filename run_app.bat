@echo off
echo Starting AI Document Assistant...

:: Start the backend in a new window
start "FastAPI Backend" cmd /k "python backend.py"

echo Waiting for backend to initialize...
timeout /t 5 /nobreak >nul

:: Start the frontend
echo Starting Streamlit Frontend...
streamlit run app.py
