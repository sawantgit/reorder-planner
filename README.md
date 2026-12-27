# Perishables Reorder Planner

How much should a dark store reorder each day so it wastes little without running out?

> The committed results come from synthetic sample data, not real sales.

## What it does
- Prepares daily demand for 20 high-selling items
- Compares three forecasts: naive, 28-day average and same-weekday average
- Sets order-up-to levels using forecast demand and safety stock
- Simulates expiring batches to compare FIFO and FEFO picking
- Shows the trade-off between fill rate and waste

## Sample result
From synthetic data, not real sales.

![Service vs waste trade-off](reports/tradeoff.png)

## Method
The forecast is selected on 90 validation days and reported on the following 90 test days.

Order-up-to level = forecast demand over lead time + safety factor × standard deviation of forecast error

## Run it
```
pip install -r requirements.txt
python run_all.py
python sensitivity.py
python analysis.py
python -m pytest
```
Start with `reports/results.md`.

## Data
Download `sales_train_validation.csv` and `calendar.csv` from Kaggle's M5 Forecasting - Accuracy competition and place them in `data/`. Without them, the code runs on synthetic data and labels the results that way.

## Project structure
- `src/prepare.py`: loads or generates demand
- `src/forecast.py`: forecasting and error measures
- `src/simulate.py`: stock simulation with expiry
- `run_all.py`: runs the full pipeline
- `sensitivity.py`: tests different shelf lives
- `analysis.py`: item-level, lead-time and cost analysis
- `tests/`: checks for the simulation

## Assumptions
- Lead time is 2 days
- Batches arrive with 2 to 5 sellable days left; FEFO's advantage depends on this variation
- Unmet demand is lost
- Orders are daily, with no pack sizes or minimums

## Limitations
- M5 is US supermarket data, not Indian quick commerce
- Not every food item in it is perishable
- Recorded sales understate demand during stockouts
- Costs are not modelled
- The order rule ignores stock that is about to expire

## Tech stack
Python, pandas, NumPy, Matplotlib, tabulate, pytest
