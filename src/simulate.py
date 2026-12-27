"""Day-by-day stock simulation for one item, with batches that expire."""
import numpy as np


def simulate(demand, targets, shelf_lives, lead, policy, warmup=0):
    """
    demand[d]      units customers want on day d
    targets[d]     order-up-to level used for the order placed at the end of day d
    shelf_lives[d] sellable days of a batch that arrives on day d
    lead           days from order to arrival (at least 1)
    policy         "FIFO" (oldest arrival first) or "FEFO" (earliest expiry first)
    """
    stock, pipeline = [], {}          # stock rows: [arrival, expiry, qty]
    totals = dict(demand=0, sold=0, wasted=0, received=0)
    key = 0 if policy == "FIFO" else 1

    for day, wanted in enumerate(demand):
        arriving = pipeline.pop(day, 0)
        if arriving:
            stock.append([day, day + int(shelf_lives[day]), arriving])

        stock.sort(key=lambda b: (b[key], b[0]))
        left = int(wanted)
        for batch in stock:
            take = min(batch[2], left)
            batch[2] -= take
            left -= take

        wasted = sum(b[2] for b in stock if b[1] <= day + 1)
        stock = [b for b in stock if b[1] > day + 1 and b[2] > 0]

        position = sum(b[2] for b in stock) + sum(pipeline.values())
        order = max(0, int(np.ceil(targets[day] - position)))
        if order:
            pipeline[day + lead] = pipeline.get(day + lead, 0) + order

        if day >= warmup:
            totals["demand"] += int(wanted)
            totals["sold"] += int(wanted) - left
            totals["wasted"] += wasted
            totals["received"] += arriving

    totals["end_stock"] = sum(b[2] for b in stock)
    return totals
