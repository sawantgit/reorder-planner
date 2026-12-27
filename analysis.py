"""Deeper analysis: per-item results, lead-time test and cost-based safety factor."""
import numpy as np
import pandas as pd

from run_all import (LEAD_DAYS, REPORTS, SAFETY_FACTORS, SHELF_LIFE_RANGE,
                     TEST_DAYS, VALID_DAYS, WARMUP)
from src.forecast import MODELS, horizon_error_std, wape
from src.prepare import load_demand
from src.simulate import simulate

ITEM_FACTOR = 1.0
COST_RATIOS = [0.25, 0.5, 1, 2, 4, 8]   # cost of 1 wasted unit / margin of 1 lost sale


def main():
    REPORTS.mkdir(exist_ok=True)
    demand, source = load_demand()
    items = {k: g.sort_values("date").units.to_numpy() for k, g in demand.groupby("item_id")}
    series = list(items.values())
    n = len(series[0])
    test_start = n - TEST_DAYS
    valid_start = test_start - VALID_DAYS
    start = test_start - WARMUP
    best = min(MODELS, key=lambda m: round(100 * wape(series, MODELS[m], valid_start, test_start), 1))
    model = MODELS[best]

    def run(i, y, z, lead, policy):
        sigma = horizon_error_std(y, model, valid_start, test_start, lead)
        targets = np.array([model(y[:d + 1], lead).sum() for d in range(start, n)]) + z * sigma
        shelf = np.random.default_rng(1000 + i).integers(
            SHELF_LIFE_RANGE[0], SHELF_LIFE_RANGE[1] + 1, n - start)
        return simulate(y[start:], targets, shelf, lead, policy, WARMUP)

    rows = []
    for i, (name, y) in enumerate(items.items()):
        r = run(i, y, ITEM_FACTOR, LEAD_DAYS, "FEFO")
        test = y[test_start:]
        rows.append({"item_id": name, "mean_daily": round(float(test.mean()), 1),
                     "cv": round(float(test.std() / test.mean()), 2),
                     "wape_%": round(100 * wape([y], model, test_start, n), 1),
                     "fill_rate_%": round(100 * r["sold"] / r["demand"], 1),
                     "waste_%": round(100 * r["wasted"] / r["received"], 2)})
    pd.DataFrame(rows).to_csv(REPORTS / "item_results.csv", index=False)

    rows = []
    for lead in (1, 2, 3):
        total = dict(demand=0, sold=0, wasted=0, received=0)
        for i, y in enumerate(series):
            r = run(i, y, ITEM_FACTOR, lead, "FEFO")
            for key in total:
                total[key] += r[key]
        rows.append({"lead_days": lead,
                     "fill_rate_%": round(100 * total["sold"] / total["demand"], 2),
                     "waste_%": round(100 * total["wasted"] / total["received"], 2),
                     "units_lost": total["demand"] - total["sold"],
                     "units_wasted": total["wasted"]})
    pd.DataFrame(rows).to_csv(REPORTS / "leadtime.csv", index=False)

    sim = pd.read_csv(REPORTS / "simulation_results.csv")
    sim = sim[sim.picking == "FEFO"]
    rows = []
    for ratio in COST_RATIOS:
        cost = sim.units_lost + ratio * sim.units_wasted
        row = {"cost_ratio": ratio}
        row.update({f"z{z:g}": int(round(c)) for z, c in zip(SAFETY_FACTORS, cost)})
        row["best_z"] = float(sim.safety_factor.loc[cost.idxmin()])
        rows.append(row)
    pd.DataFrame(rows).to_csv(REPORTS / "cost_choice.csv", index=False)

    for f in ("item_results", "leadtime", "cost_choice"):
        print(pd.read_csv(REPORTS / f"{f}.csv").to_string(index=False), "\n")


if __name__ == "__main__":
    main()
