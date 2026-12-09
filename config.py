"""Central settings. Values come from environment variables (.env file) with safe defaults."""
import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional
    pass


def _f(name, default):
    return float(os.getenv(name, default))


def _i(name, default):
    return int(os.getenv(name, default))


@dataclass
class Config:
    # Strategy
    fast: int = _i("SMA_FAST", 20)
    slow: int = _i("SMA_SLOW", 50)

    # Capital and risk
    capital: float = _f("CAPITAL", 100000)          # starting capital in INR
    risk_per_trade_pct: float = _f("RISK_PER_TRADE_PCT", 0.01)   # risk 1% of equity per trade
    stop_loss_pct: float = _f("STOP_LOSS_PCT", 0.02)             # exit if price falls 2% below entry
    max_position_pct: float = _f("MAX_POSITION_PCT", 0.25)       # never put >25% of equity in one stock
    max_daily_loss_pct: float = _f("MAX_DAILY_LOSS_PCT", 0.02)   # stop trading for the day at -2%
    fee_pct: float = _f("FEE_PCT", 0.0005)                       # rough brokerage + taxes per side

    # Safety switch: real orders only when this is exactly "true"
    live_trading: bool = os.getenv("LIVE_TRADING", "false").lower() == "true"

    # Broker credentials (leave empty for paper trading)
    broker: str = os.getenv("BROKER", "paper")       # paper | zerodha
    api_key: str = os.getenv("BROKER_API_KEY", "")
    api_secret: str = os.getenv("BROKER_API_SECRET", "")
    access_token: str = os.getenv("BROKER_ACCESS_TOKEN", "")
