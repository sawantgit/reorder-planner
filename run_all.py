"""Run the whole project: forecast, set reorder levels, simulate FIFO vs FEFO."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.forecast import MODELS, horizon_error_std, wape
from src.prepare import load_demand
from src.simulate import simulate

# assumptions (M5 has none of these): change them and re-run
LEAD_DAYS = 2
SHELF_LIFE_RANGE = (2, 5)         # sellable days left when a batch arrives
SAFETY_FACTORS = [0.0, 0.5, 1.0, 1.65, 2.33]
PLAN_FACTOR = 1.0
VALID_DAYS = TEST_DAYS = 90
WARMUP = 14
REPORTS = Path(__file__).parent / "reports"


def main():
    REPORTS.mkdir(exist_ok=True)
    demand, source = load_demand()
    items = {name: g.sort_values("date").units.to_numpy()
             for name, g in demand.groupby("item_id")}
    series = list(items.values())
    n = len(series[0])
    test_start = n - TEST_DAYS
    valid_start = test_start - VALID_DAYS

    # 1. choose the model on validation days, report it on unseen test days
    accuracy = pd.DataFrame([
        {"model": name,
         "validation_WAPE_%": round(100 * wape(series, m, valid_start, test_start), 1),
         "test_WAPE_%": round(100 * wape(series, m, test_start, n), 1)}
        for name, m in MODELS.items()])
    best = accuracy.loc[accuracy["validation_WAPE_%"].idxmin(), "model"]
    model = MODELS[best]
    sigma = {k: horizon_error_std(y, model, valid_start, test_start, LEAD_DAYS)
             for k, y in items.items()}

    # 2. simulate the test period for each safety factor and picking rule
    start = test_start - WARMUP
    forecasts = {k: np.array([model(y[:d + 1], LEAD_DAYS).sum() for d in range(start, n)])
                 for k, y in items.items()}
    rows = []
    for z in SAFETY_FACTORS:
        for policy in ("FIFO", "FEFO"):
            total = dict(demand=0, sold=0, wasted=0, received=0)
            for i, (name, y) in enumerate(items.items()):
                # same seed for both policies, so they face identical batches
                shelf = np.random.default_rng(1000 + i).integers(
                    SHELF_LIFE_RANGE[0], SHELF_LIFE_RANGE[1] + 1, n - start)
                result = simulate(y[start:], forecasts[name] + z * sigma[name],
                                  shelf, LEAD_DAYS, policy, WARMUP)
                for key in total:
                    total[key] += result[key]
            rows.append({"safety_factor": z, "picking": policy,
                         "fill_rate_%": round(100 * total["sold"] / total["demand"], 2),
                         "waste_%": round(100 * total["wasted"] / total["received"], 2),
                         "units_wasted": total["wasted"],
                         "units_lost": total["demand"] - total["sold"]})
    results = pd.DataFrame(rows)

    # 3. reorder levels for the next cycle
    plan = pd.DataFrame([
        {"item_id": k,
         "forecast_lead_time_demand": round(float(model(y, LEAD_DAYS).sum()), 1),
         "safety_stock": round(PLAN_FACTOR * sigma[k], 1),
         "order_up_to": int(np.ceil(model(y, LEAD_DAYS).sum() + PLAN_FACTOR * sigma[k]))}
        for k, y in items.items()])

    accuracy.to_csv(REPORTS / "forecast_accuracy.csv", index=False)
    results.to_csv(REPORTS / "simulation_results.csv", index=False)
    plan.to_csv(REPORTS / "reorder_plan.csv", index=False)

    # 4. data behind the demand and forecast charts
    weekday = demand.groupby([demand.date.dt.day_of_week.rename("day_no"),
                              demand.date.dt.day_name().rename("day")]).units.mean().round(1)
    weekday.reset_index().to_csv(REPORTS / "demand_by_weekday.csv", index=False)
    name, y = next(iter(items.items()))
    dates = demand[demand.item_id == name].sort_values("date").date.to_numpy()
    pd.DataFrame({"item_id": name, "date": dates[-28:], "actual": y[-28:],
                  "forecast": [round(float(model(y[:t], 1)[0]), 1) for t in range(n - 28, n)]}
                 ).to_csv(REPORTS / "forecast_vs_actual.csv", index=False)

    plt.figure(figsize=(7, 4.5))
    for policy, group in results.groupby("picking"):
        plt.plot(group["fill_rate_%"], group["waste_%"], marker="o", label=policy)
    plt.xlabel("Fill rate (%)")
    plt.ylabel("Waste (% of units received)")
    plt.title("Service vs waste trade-off")
    plt.legend()
    plt.tight_layout()
    plt.savefig(REPORTS / "tradeoff.png", dpi=150)

    text = (f"# Results\n\nData: **{source}**\n\nSelected model: `{best}`\n\n"
            f"## Forecast accuracy\n\n{accuracy.to_markdown(index=False)}\n\n"
            f"## Simulation (last {TEST_DAYS} days)\n\n{results.to_markdown(index=False)}\n\n"
            "![trade-off](tradeoff.png)\n")
    (REPORTS / "results.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
