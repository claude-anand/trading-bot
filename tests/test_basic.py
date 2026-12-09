import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest

from backtest import backtest
from brokers import PaperBroker, ZerodhaBroker
from config import Config
from data import synthetic
from risk import DailyLossGuard, position_size


def test_position_size_respects_cap_and_risk():
    # risk-based: 100000*1% / (100*2%) = 500 shares, cap: 25000/100 = 250 shares
    assert position_size(100000, 100, 0.01, 0.02, 0.25) == 250
    assert position_size(100000, 100, 0.001, 0.02, 0.25) == 50


def test_daily_loss_guard():
    g = DailyLossGuard(100000, 0.02)
    assert g.allow_trading(99000)
    assert not g.allow_trading(97000)


def test_paper_broker_buy_sell():
    b = PaperBroker(10000)
    b.place_order("X", "BUY", 10, 100)
    assert b.position("X") == 10 and b.cash == 9000
    b.place_order("X", "SELL", 10, 110)
    assert b.position("X") == 0 and b.cash == 10100


def test_live_broker_locked_by_default():
    with pytest.raises(RuntimeError):
        ZerodhaBroker(Config(live_trading=False))


def test_backtest_runs():
    stats, trades, curve = backtest(synthetic(), Config())
    assert stats["end_equity"] > 0 and len(curve) == 750
