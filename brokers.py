"""Broker adapters. PaperBroker simulates orders; ZerodhaBroker sends real ones (locked by default)."""
from abc import ABC, abstractmethod

from config import Config


class Broker(ABC):
    @abstractmethod
    def place_order(self, symbol: str, side: str, qty: int, price: float) -> dict: ...

    @abstractmethod
    def position(self, symbol: str) -> int: ...


class PaperBroker(Broker):
    """Pretend broker for testing. No real money, no network."""

    def __init__(self, cash: float, fee_pct: float = 0.0):
        self.cash = cash
        self.fee_pct = fee_pct
        self.positions = {}
        self.log = []

    def place_order(self, symbol, side, qty, price):
        cost = qty * price
        fee = cost * self.fee_pct
        if side == "BUY":
            if cost + fee > self.cash:
                raise ValueError("Not enough cash")
            self.cash -= cost + fee
            self.positions[symbol] = self.positions.get(symbol, 0) + qty
        elif side == "SELL":
            if self.positions.get(symbol, 0) < qty:
                raise ValueError("Not enough shares")
            self.cash += cost - fee
            self.positions[symbol] -= qty
        else:
            raise ValueError("side must be BUY or SELL")
        order = {"symbol": symbol, "side": side, "qty": qty, "price": price, "paper": True}
        self.log.append(order)
        return order

    def position(self, symbol):
        return self.positions.get(symbol, 0)


class ZerodhaBroker(Broker):
    """Real orders through Kite Connect. Requires `pip install kiteconnect`,
    credentials in .env, and LIVE_TRADING=true. Test thoroughly on paper first."""

    def __init__(self, cfg: Config):
        if not cfg.live_trading:
            raise RuntimeError("LIVE_TRADING is not 'true'. Refusing to create a live broker.")
        from kiteconnect import KiteConnect  # imported lazily so paper mode needs no extra install
        self.kite = KiteConnect(api_key=cfg.api_key)
        self.kite.set_access_token(cfg.access_token)

    def place_order(self, symbol, side, qty, price):
        order_id = self.kite.place_order(
            variety=self.kite.VARIETY_REGULAR,
            exchange=self.kite.EXCHANGE_NSE,
            tradingsymbol=symbol,
            transaction_type=side,
            quantity=qty,
            product=self.kite.PRODUCT_CNC,
            order_type=self.kite.ORDER_TYPE_MARKET,
        )
        return {"order_id": order_id, "symbol": symbol, "side": side, "qty": qty, "paper": False}

    def position(self, symbol):
        for p in self.kite.positions().get("net", []):
            if p["tradingsymbol"] == symbol:
                return int(p["quantity"])
        return 0


def make_broker(cfg: Config) -> Broker:
    if cfg.broker == "zerodha":
        return ZerodhaBroker(cfg)
    return PaperBroker(cfg.capital, cfg.fee_pct)
