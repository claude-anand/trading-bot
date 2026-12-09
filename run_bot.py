"""Daily decision runner. Reads the latest prices, decides BUY / SELL / HOLD, and places the order
through the configured broker (paper by default).

    python run_bot.py data/RELIANCE.csv RELIANCE
"""
import sys

from brokers import make_broker
from config import Config
from data import load_csv, synthetic
from risk import DailyLossGuard, position_size
from strategy import sma_signals


def decide_and_trade(df, symbol, cfg, broker):
    sig = sma_signals(df, cfg.fast, cfg.slow)
    last = sig.iloc[-1]
    price = float(last["close"])
    held = broker.position(symbol)
    equity = getattr(broker, "cash", cfg.capital) + held * price
    guard = DailyLossGuard(cfg.capital, cfg.max_daily_loss_pct)

    if not guard.allow_trading(equity):
        return "HALT: daily loss limit reached"

    if held == 0 and last["signal"] == 1:
        qty = position_size(equity, price, cfg.risk_per_trade_pct, cfg.stop_loss_pct, cfg.max_position_pct)
        if qty > 0:
            broker.place_order(symbol, "BUY", qty, price)
            return f"BUY {qty} {symbol} @ {price:.2f}"
    elif held > 0 and last["signal"] == 0:
        broker.place_order(symbol, "SELL", held, price)
        return f"SELL {held} {symbol} @ {price:.2f}"
    return "HOLD"


if __name__ == "__main__":
    cfg = Config()
    symbol = sys.argv[2] if len(sys.argv) > 2 else "DEMO"
    df = load_csv(sys.argv[1]) if len(sys.argv) > 1 else synthetic()
    broker = make_broker(cfg)
    mode = "LIVE" if cfg.live_trading else "PAPER"
    print(f"[{mode}] {decide_and_trade(df, symbol, cfg, broker)}")
