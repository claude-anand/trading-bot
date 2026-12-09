# Trading Bot Starter

A small, safe-by-default starter for rule-based trading. It begins in **paper mode** (no real money).

## Files
| File | Purpose |
|---|---|
| `strategy.py` | Moving-average crossover signals (swap in your own rules here) |
| `risk.py` | Position sizing and daily loss limit |
| `brokers.py` | `PaperBroker` (simulated) and `ZerodhaBroker` (real, locked by default) |
| `backtest.py` | Test the strategy on historical prices |
| `run_bot.py` | Make today's BUY / SELL / HOLD decision and place the order |
| `config.py` / `.env.example` | All settings, read from environment variables |

## Quick start
- Windows: run `setup.bat`. Mac/Linux: run `bash setup.sh`. Then `python fetch_data.py RELIANCE TCS INFY` downloads 5 years of daily prices into `data/`.

## Manual setup
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # then edit values
pytest                                                 # all tests should pass
```

## Steps to follow
1. **Backtest on real data.** Download daily prices as CSV with columns `date,open,high,low,close,volume`, put it in `data/`, run `python backtest.py data/RELIANCE.csv`.
2. **Tune and sanity-check.** Be wary of results that look too good; test several stocks and time periods.
3. **Paper trade** for several weeks: `python run_bot.py data/RELIANCE.csv RELIANCE` (run once per day after market close with fresh data).
4. **Open a broker API account** (Zerodha Kite Connect, Upstox, Angel One, Dhan). Put keys in `.env` only.
5. **Go live small:** set `BROKER=zerodha`, `LIVE_TRADING=true`, `pip install kiteconnect`, start with tiny capital. Check your broker's rules for algo orders (SEBI).

## Safety rules built in
- `LIVE_TRADING` defaults to `false`; the live broker refuses to start unless it is `true`.
- Position size is limited by risk per trade and a maximum share of equity.
- Trading halts for the day after the daily loss limit.
- `.env` and CSV data are git-ignored so secrets stay off GitHub.

## Limits of this starter
- Long-only, one stock, daily bars, stop-loss checked on closing prices.
- Fetching live prices from the broker is not wired in; you supply CSV data for now.
- Past performance does not predict future results. This is not financial advice.
