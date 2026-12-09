"""Price data helpers. Expected columns: date, open, high, low, close, volume."""
import numpy as np
import pandas as pd


def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    missing = {"date", "open", "high", "low", "close", "volume"} - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    return df


def synthetic(n: int = 750, seed: int = 7, start_price: float = 1000.0) -> pd.DataFrame:
    """Random-walk prices for testing the plumbing. NOT real market data."""
    rng = np.random.default_rng(seed)
    returns = rng.normal(0.0004, 0.012, n)
    close = start_price * np.exp(np.cumsum(returns))
    open_ = np.concatenate([[start_price], close[:-1]])
    high = np.maximum(open_, close) * (1 + rng.uniform(0, 0.005, n))
    low = np.minimum(open_, close) * (1 - rng.uniform(0, 0.005, n))
    return pd.DataFrame({
        "date": pd.bdate_range("2023-01-02", periods=n),
        "open": open_, "high": high, "low": low, "close": close,
        "volume": rng.integers(100_000, 1_000_000, n),
    })
