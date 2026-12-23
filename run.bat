@echo off
cd /d "%~dp0"
if not exist .venv python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt || goto :end
python train.py || goto :end
streamlit run app.py
:end
pause
