"""Download daily price history for NSE stocks into data/ as CSV (via Yahoo Finance).

    python fetch_data.py RELIANCE TCS INFY          # 5 years by default
    python fetch_data.py RELIANCE --years 3
"""
import argparse
import os

import pandas as pd


def fetch(symbol: str, years: int = 5) -> pd.DataFrame:
    import yfinance as yf  # imported here so the rest of the project works without it

    ticker = symbol if "." in symbol else f"{symbol}.NS"   # .NS = NSE, use .BO for BSE
    df = yf.download(ticker, period=f"{years}y", interval="1d", auto_adjust=True, progress=False)
    if df is None or df.empty:
        raise RuntimeError(f"No data returned for {ticker}. Check the symbol.")
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.reset_index()
    df.columns = [str(c).lower() for c in df.columns]
    df = df.rename(columns={"datetime": "date"})
    return df[["date", "open", "high", "low", "close", "volume"]]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("symbols", nargs="+", help="NSE symbols, e.g. RELIANCE TCS")
    ap.add_argument("--years", type=int, default=5)
    args = ap.parse_args()

    os.makedirs("data", exist_ok=True)
    for s in args.symbols:
        df = fetch(s, args.years)
        path = os.path.join("data", f"{s.upper().replace('.NS', '')}.csv")
        df.to_csv(path, index=False)
        print(f"Saved {len(df)} rows -> {path}")
