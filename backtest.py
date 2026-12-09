"""Backtester. Long-only. A signal on bar i-1 is acted on at the close of bar i (no look-ahead).

Usage:
    python backtest.py                    # runs on synthetic data
    python backtest.py data/RELIANCE.csv  # runs on your CSV
"""
import sys

import pandas as pd

from config import Config
from data import load_csv, synthetic
from risk import position_size
from strategy import sma_signals


def backtest(df: pd.DataFrame, cfg: Config):
    sig = sma_signals(df, cfg.fast, cfg.slow)
    cash, qty, entry = cfg.capital, 0, 0.0
    stopped = False  # after a stop-out, wait for a fresh signal before re-entering
    trades, equity_curve = [], []

    for i in range(len(sig)):
        price = float(sig["close"].iloc[i])
        prev_sig = int(sig["signal"].iloc[i - 1]) if i > 0 else 0

        if prev_sig == 0:
            stopped = False

        if qty > 0 and (price <= entry * (1 - cfg.stop_loss_pct) or prev_sig == 0):
            reason = "stop" if price <= entry * (1 - cfg.stop_loss_pct) else "signal"
            proceeds = qty * price * (1 - cfg.fee_pct)
            trades.append({"date": sig["date"].iloc[i], "exit": price, "entry": entry, "qty": qty,
                           "pnl": proceeds - qty * entry * (1 + cfg.fee_pct), "reason": reason})
            cash += proceeds
            stopped = reason == "stop"
            qty = 0
        elif qty == 0 and prev_sig == 1 and not stopped:
            equity = cash
            n = position_size(equity, price, cfg.risk_per_trade_pct, cfg.stop_loss_pct, cfg.max_position_pct)
            if n > 0 and n * price * (1 + cfg.fee_pct) <= cash:
                cash -= n * price * (1 + cfg.fee_pct)
                qty, entry = n, price

        equity_curve.append(cash + qty * price)

    curve = pd.Series(equity_curve, index=sig["date"])
    drawdown = (curve / curve.cummax() - 1).min()
    wins = [t for t in trades if t["pnl"] > 0]
    return {
        "start_equity": cfg.capital,
        "end_equity": round(float(curve.iloc[-1]), 2),
        "return_pct": round((curve.iloc[-1] / cfg.capital - 1) * 100, 2),
        "max_drawdown_pct": round(float(drawdown) * 100, 2),
        "trades": len(trades),
        "win_rate_pct": round(len(wins) / len(trades) * 100, 1) if trades else 0.0,
    }, pd.DataFrame(trades), curve


if __name__ == "__main__":
    cfg = Config()
    if len(sys.argv) > 1:
        df = load_csv(sys.argv[1])
        label = sys.argv[1]
    else:
        df = synthetic()
        label = "synthetic random data (plumbing test only)"
    stats, trades, _ = backtest(df, cfg)
    print(f"Backtest on {label}")
    for k, v in stats.items():
        print(f"  {k}: {v}")
