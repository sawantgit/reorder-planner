# Perishables Reorder Planner

How much should a dark store reorder each day so it wastes little without running out?

## Approach
1. Take daily demand for 20 high-selling items.
2. Compare three forecasts (naive, 28-day average, same-weekday average). The model is chosen on 90 validation days and reported on 90 later test days.
3. Set an order-up-to level: forecast demand over the lead time + safety factor x forecast error spread.
4. Simulate the test period with expiring batches, comparing FIFO and FEFO picking at several safety factors.

## Run
    pip install -r requirements.txt
    python run_all.py
    python -m pytest

Outputs are written to `reports/`; start with `reports/results.md`.

## Data
Put `sales_train_validation.csv` and `calendar.csv` from Kaggle's *M5 Forecasting - Accuracy* competition in `data/`. Without them, the code runs on synthetic data and labels the results that way. The raw files are not included in this repository.

## Assumptions
- Lead time is 2 days; a batch arrives with 2 to 5 sellable days left (random).
- Unmet demand is lost. Orders are placed daily with no pack sizes or minimums.

## Limitations
- M5 is US supermarket data, not Indian quick commerce, and not every food item in it is perishable.
- Recorded sales understate demand on days an item was out of stock.
- No costs are modelled, so the trade-off is in units, not rupees.
