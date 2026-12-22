"""Vibration trend: smoothing, anomaly flags and time-to-limit forecast."""
import numpy as np
import pandas as pd


def analyse(rms, limit=7.1, window=24):
    """rms: hourly vibration readings (mm/s). Returns (table, hours until limit or None)."""
    s = pd.Series(rms, dtype=float)
    past = s.shift(1).rolling(window, min_periods=window)
    table = pd.DataFrame({"rms": s, "mean": s.rolling(window, min_periods=1).mean(),
                          "anomaly": (s - past.mean()) > 4 * past.std()})
    recent = s[~table["anomaly"]].tail(5 * window)
    slope, start = np.polyfit(np.arange(len(recent)), recent, 1)
    now = start + slope * (len(recent) - 1)
    if now >= limit:
        return table, 0.0
    return table, float((limit - now) / slope) if slope > 1e-6 else None
