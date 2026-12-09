#!/usr/bin/env bash
# One-command setup for Mac/Linux:  bash setup.sh
set -e
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
pytest -q
echo
echo "Setup done. Next:"
echo "  source .venv/bin/activate"
echo "  python fetch_data.py RELIANCE TCS INFY"
echo "  python backtest.py data/RELIANCE.csv"
