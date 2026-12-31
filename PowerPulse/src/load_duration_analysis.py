"""Load duration curve and demand statistics for PowerPulse.

Each valid, unique timestamp contributes one minute-average power observation.
"""

from __future__ import annotations

from collections.abc import Iterable

import numpy as np
import pandas as pd

from .time_series import unique_minutes

POWER_COLUMN = "Global_active_power"
LOAD_COLUMN = "Demand (kW)"


def load_duration_curve(d: pd.DataFrame) -> pd.DataFrame:
    """Return valid unique demand observations ranked highest to lowest.

    The output uses a one-based rank index and retains each source timestamp.
    """
    if POWER_COLUMN not in d.columns:
        raise KeyError(f"Required column is missing: {POWER_COLUMN}")

    observations = unique_minutes(d)[[POWER_COLUMN]].copy()
    observations[POWER_COLUMN] = pd.to_numeric(
        observations[POWER_COLUMN], errors="coerce"
    )
    values = observations[POWER_COLUMN].to_numpy(dtype=float)
    observations = observations.loc[np.isfinite(values)]

    if observations.empty:
        return pd.DataFrame(
            columns=["Timestamp", LOAD_COLUMN],
            index=pd.RangeIndex(1, name="Rank"),
        )

    result = observations.rename(columns={POWER_COLUMN: LOAD_COLUMN})
    result.insert(0, "Timestamp", result.index)
    result = result.sort_values(LOAD_COLUMN, ascending=False, kind="mergesort")
    result.index = pd.RangeIndex(1, len(result) + 1, name="Rank")
    return result


def demand_summary(d: pd.DataFrame) -> dict[str, float]:
    """Calculate peak, mean and minimum demand in kW."""
    values = load_duration_curve(d)[LOAD_COLUMN]
    if values.empty:
        return {
            "Peak demand (kW)": float("nan"),
            "Average demand (kW)": float("nan"),
            "Minimum demand (kW)": float("nan"),
        }
    return {
        "Peak demand (kW)": float(values.max()),
        "Average demand (kW)": float(values.mean()),
        "Minimum demand (kW)": float(values.min()),
    }


def duration_at_or_above(
    d: pd.DataFrame, thresholds: Iterable[float]
) -> pd.DataFrame:
    """Calculate the observed-time percentage meeting each kW threshold.

    Only valid, unique active-power observations form the denominator.
    """
    values = load_duration_curve(d)[LOAD_COLUMN]
    total = len(values)
    rows = []
    for raw_threshold in thresholds:
        threshold = float(raw_threshold)
        count = int((values >= threshold).sum()) if total else 0
        rows.append(
            {
                "Threshold (kW)": threshold,
                "Minutes at/above": count,
                "Observed minutes": total,
                "Time at/above (%)": (
                    100.0 * count / total if total else float("nan")
                ),
            }
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Threshold (kW)",
            "Minutes at/above",
            "Observed minutes",
            "Time at/above (%)",
        ],
    )
