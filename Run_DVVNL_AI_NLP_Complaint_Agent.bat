@echo off
title DVVNL Kanpur Dehat AI Complaint Agent
cd /d "%~dp0"

echo ========================================================
echo   DVVNL Kanpur Dehat - AI Complaint Auto-Assignment Agent
echo ========================================================
echo Launching Streamlit interface...
where streamlit >nul 2>nul
if %errorlevel% equ 0 (
    start "" http://localhost:8501
    streamlit run Automating_Complaint_Resolution_AI_NLP_Agent_DVVNL.py --server.port 8501 --server.headless true
) else (
    start "" http://localhost:8501
    python -m streamlit run Automating_Complaint_Resolution_AI_NLP_Agent_DVVNL.py --server.port 8501 --server.headless true
)
pause
