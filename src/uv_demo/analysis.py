import numpy as np
import pandas as pd


def summarize(values: list[float]) -> dict[str, float]:
    if not values:
        raise ValueError("values must not be empty")
    series = pd.Series(values, dtype="float64")
    return {
        "sum": float(series.sum()),
        "mean": float(np.mean(series.to_numpy())),
    }