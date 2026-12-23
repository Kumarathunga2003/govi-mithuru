"""Generate SYNTHETIC daily wholesale prices for development and testing.

IMPORTANT: these numbers are artificial. They are NOT HARTI or Department of
Agriculture figures. Replace them with authorised historical data before
any real use (see Documents/SRS and the data licensing note in the README).

Usage (from the backend folder):
    python scripts/generate_sample_data.py
Writes data/sample_prices.csv
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

OUTPUT = Path(__file__).resolve().parent.parent / "data" / "sample_prices.csv"

VEGETABLES = {
    # base LKR/kg, seasonal amplitude, noise std
    "tomato": (200, 35, 12),
    "carrot": (180, 20, 8),
    "beans": (260, 30, 10),
}
MARKETS = {
    # market-specific price offset in LKR/kg
    "Dambulla": 0,
    "Peliyagoda": 15,
    "Nuwara Eliya": 25,
}


def generate(start: str = "2024-01-01", end: str = "2025-12-31", seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.date_range(start, end, freq="D")
    t = np.arange(len(dates))
    rows = []
    for veg, (base, amplitude, noise) in VEGETABLES.items():
        seasonal = amplitude * np.sin(2 * np.pi * t / 365.0 + rng.uniform(0, np.pi))
        trend = 0.02 * t
        for market, offset in MARKETS.items():
            values = base + offset + seasonal + trend + rng.normal(0, noise, len(t))
            values = np.clip(values, 20, None)
            for d, v in zip(dates, values):
                rows.append(
                    {"date": d.date().isoformat(), "vegetable": veg, "market": market,
                     "price_lkr_per_kg": round(float(v), 2)}
                )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    df = generate()
    df.to_csv(OUTPUT, index=False)
    print(f"Wrote {len(df)} synthetic rows to {OUTPUT}")
