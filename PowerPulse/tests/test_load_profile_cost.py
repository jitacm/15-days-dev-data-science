import pandas as pd
from src.load_profile_cost import (
    add_time_features,
    compare_weekday_weekend,
    estimate_slab_cost,
)


def test_weekday_weekend_split():
    # 2006-12-16 is Saturday (weekend), 2006-12-18 is Monday (weekday)
    sample = pd.DataFrame({
        "timestamp": pd.to_datetime([
            "2006-12-16 10:00:00",
            "2006-12-18 19:00:00",
        ]),
        "Global_active_power": [3.0, 6.0],
    })

    out = add_time_features(sample)
    summary = compare_weekday_weekend(out).set_index("day_type")

    assert summary.loc["weekend", "valid_minutes"] == 1
    assert summary.loc["weekday", "valid_minutes"] == 1
    assert round(summary.loc["weekend", "total_kwh"], 4) == 0.05
    assert round(summary.loc["weekday", "total_kwh"], 4) == 0.10


def test_estimate_slab_cost():
    assert estimate_slab_cost(0) == 0.0
    assert estimate_slab_cost(100) == 400.0
    assert estimate_slab_cost(250) == 400.0 + (150.0 * 6.0)
    assert estimate_slab_cost(350) == 400.0 + (200.0 * 6.0) + (50.0 * 8.5)
