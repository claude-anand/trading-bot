"""Risk controls. Every order should pass through these."""
import math


def position_size(equity: float, price: float, risk_pct: float, stop_pct: float, max_position_pct: float) -> int:
    """Shares to buy so that hitting the stop loses about risk_pct of equity,
    capped so the position is never more than max_position_pct of equity."""
    if price <= 0 or stop_pct <= 0:
        return 0
    by_risk = (equity * risk_pct) / (price * stop_pct)
    by_cap = (equity * max_position_pct) / price
    return max(0, math.floor(min(by_risk, by_cap)))


class DailyLossGuard:
    """Blocks new trades once the day's loss passes the limit."""

    def __init__(self, start_equity: float, max_loss_pct: float):
        self.start_equity = start_equity
        self.max_loss_pct = max_loss_pct

    def allow_trading(self, equity_now: float) -> bool:
        return equity_now > self.start_equity * (1 - self.max_loss_pct)
