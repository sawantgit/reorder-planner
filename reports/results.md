# Results

Data: **SYNTHETIC sample data (not real sales)**

Selected model: `weekday_average`

## Forecast accuracy

| model           |   validation_WAPE_% |   test_WAPE_% |
|:----------------|--------------------:|--------------:|
| naive           |                42   |          40.6 |
| moving_average  |                31.7 |          31.5 |
| weekday_average |                31   |          29.3 |

## Simulation (last 90 days)

|   safety_factor | picking   |   fill_rate_% |   waste_% |   units_wasted |   units_lost |
|----------------:|:----------|--------------:|----------:|---------------:|-------------:|
|            0    | FIFO      |         87.44 |      0.58 |            331 |         8131 |
|            0    | FEFO      |         87.49 |      0.23 |            133 |         8097 |
|            0.5  | FIFO      |         92.79 |      1.06 |            644 |         4669 |
|            0.5  | FEFO      |         92.86 |      0.47 |            285 |         4620 |
|            1    | FIFO      |         96    |      2.04 |           1292 |         2587 |
|            1    | FEFO      |         96.09 |      1.02 |            641 |         2529 |
|            1.65 | FIFO      |         98.17 |      4.3  |           2846 |         1184 |
|            1.65 | FEFO      |         98.22 |      2.28 |           1481 |         1154 |
|            2.33 | FIFO      |         99.06 |      7.56 |           5229 |          607 |
|            2.33 | FEFO      |         99.07 |      4.46 |           2992 |          599 |

![trade-off](tradeoff.png)
