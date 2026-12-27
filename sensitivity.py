"""How much does the FIFO vs FEFO gap depend on the shelf-life assumption?"""
import numpy as np
import pandas as pd

from run_all import LEAD_DAYS, PLAN_FACTOR, REPORTS, TEST_DAYS, VALID_DAYS, WARMUP
from src.forecast import MODELS, horizon_error_std, wape
from src.prepare import load_demand
from src.simulate import simulate

RANGES = [(3, 3), (3, 4), (2, 4), (2, 5), (2, 6)]


def main():
    REPORTS.mkdir(exist_ok=True)
    demand, source = load_demand()
    series = [g.sort_values("date").units.to_numpy() for _, g in demand.groupby("item_id")]
    n = len(series[0])
    test_start = n - TEST_DAYS
    valid_start = test_start - VALID_DAYS
    best = min(MODELS, key=lambda m: round(100 * wape(series, MODELS[m], valid_start, test_start), 1))
    model = MODELS[best]
    start = test_start - WARMUP

    targets = [np.array([model(y[:d + 1], LEAD_DAYS).sum() for d in range(start, n)])
               + PLAN_FACTOR * horizon_error_std(y, model, valid_start, test_start, LEAD_DAYS)
               for y in series]
    rows = []
    for low, high in RANGES:
        wasted = {"FIFO": 0, "FEFO": 0}
        for i, y in enumerate(series):
            shelf = np.random.default_rng(1000 + i).integers(low, high + 1, n - start)
            for policy in wasted:
                wasted[policy] += simulate(y[start:], targets[i], shelf, LEAD_DAYS,
                                           policy, WARMUP)["wasted"]
        rows.append({"shelf_life_days": f"{low} to {high}",
                     "FIFO_wasted": wasted["FIFO"], "FEFO_wasted": wasted["FEFO"]})
    table = pd.DataFrame(rows)
    table.to_csv(REPORTS / "sensitivity.csv", index=False)
    print(source)
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
