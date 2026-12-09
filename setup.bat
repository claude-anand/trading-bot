@echo off
REM One-command setup for Windows: double-click or run setup.bat
python -m venv .venv
call .venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
pytest -q
echo.
echo Setup done. Next, in this window run:
echo   python fetch_data.py RELIANCE TCS INFY
echo   python backtest.py data\RELIANCE.csv
