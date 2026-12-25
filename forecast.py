"""Three simple forecasts. Each sees only history and predicts the next h days."""
import numpy as np


def naive(history, h):
    return np.full(h, history[-1], dtype=float)


def moving_average(history, h):
    return np.full(h, history[-28:].mean())


def weekday_average(history, h):
    """Average of the same weekday over the last four weeks."""
    recent = history[-28:]
    return np.array([recent[k % 7::7].mean() for k in range(h)])


MODELS = {"naive": naive, "moving_average": moving_average,
          "weekday_average": weekday_average}


def wape(series, model, start, end):
    """One-day-ahead weighted absolute percentage error, pooled over items."""
    error = actual = 0.0
    for y in series:
        for t in range(start, end):
            error += abs(y[t] - model(y[:t], 1)[0])
            actual += y[t]
    return error / actual


def horizon_error_std(y, model, start, end, h):
    """Spread of the error on total demand over h days (drives safety stock)."""
    errors = [y[t:t + h].sum() - model(y[:t], h).sum() for t in range(start, end - h + 1)]
    return float(np.std(errors))
