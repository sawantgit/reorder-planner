"""Load daily demand: the real M5 files if present, else a synthetic sample."""
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parents[1] / "data"


def load_m5(n_items=20, holdout=180):
    sales = pd.read_csv(DATA / "sales_train_validation.csv")
    calendar = pd.read_csv(DATA / "calendar.csv")
    food = sales[(sales.store_id == "CA_1") & (sales.cat_id == "FOODS")].copy()
    days = [c for c in food.columns if c.startswith("d_")]
    # pick items using the year BEFORE the holdout, so test data has no say
    food["rank_units"] = food[days[-(365 + holdout):-holdout]].sum(axis=1)
    top = food.nlargest(n_items, "rank_units")
    long = top.melt(id_vars="item_id", value_vars=days[-730:],
                    var_name="d", value_name="units")
    long = long.merge(calendar[["d", "date"]], on="d")
    long["date"] = pd.to_datetime(long["date"])
    return long[["item_id", "date", "units"]]


def make_sample(n_items=20, n_days=730, seed=42):
    rng = np.random.default_rng(seed)
    dates = pd.date_range("2024-01-01", periods=n_days)
    weekday = np.array([0.85, 0.80, 0.85, 0.90, 1.05, 1.35, 1.25])
    frames = []
    for i in range(n_items):
        base = rng.uniform(8, 60)
        season = 1 + 0.15 * np.sin(2 * np.pi * np.arange(n_days) / 365 + rng.uniform(0, 6.3))
        noise = rng.gamma(12, 1 / 12, n_days)
        units = rng.poisson(base * weekday[dates.day_of_week] * season * noise)
        frames.append(pd.DataFrame({"item_id": f"SAMPLE_{i + 1:02d}",
                                    "date": dates, "units": units}))
    return pd.concat(frames, ignore_index=True)


def load_demand():
    if (DATA / "sales_train_validation.csv").exists() and (DATA / "calendar.csv").exists():
        return load_m5(), "M5 (Walmart store CA_1, 20 top-selling food items)"
    return make_sample(), "SYNTHETIC sample data (not real sales)"
