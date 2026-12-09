"""Strategy: long when the fast moving average is above the slow one, flat otherwise."""
import pandas as pd


def sma_signals(df: pd.DataFrame, fast: int = 20, slow: int = 50) -> pd.DataFrame:
    if fast >= slow:
        raise ValueError("fast must be smaller than slow")
    out = df.copy()
    out["fast"] = out["close"].rolling(fast).mean()
    out["slow"] = out["close"].rolling(slow).mean()
    out["signal"] = (out["fast"] > out["slow"]).astype(int)
    out.loc[out["slow"].isna(), "signal"] = 0
    return out
