import numpy as np

from src.simulate import simulate


def test_units_are_conserved():
    rng = np.random.default_rng(0)
    demand = rng.poisson(10, 100)
    shelf = rng.integers(2, 6, 100)
    for policy in ("FIFO", "FEFO"):
        r = simulate(demand, np.full(100, 30), shelf, 2, policy)
        assert r["received"] == r["sold"] + r["wasted"] + r["end_stock"]
        assert r["sold"] <= r["demand"]


def test_fefo_sells_the_shorter_dated_batch_first():
    demand = [0, 0, 5, 0]
    targets = [10, 20, 0, 0]
    shelf = [9, 9, 2, 9]          # the batch arriving on day 2 is short-dated
    assert simulate(demand, targets, shelf, 1, "FIFO")["wasted"] == 10
    assert simulate(demand, targets, shelf, 1, "FEFO")["wasted"] == 5
