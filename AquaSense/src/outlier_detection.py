"""Detect outliers in AquaSense numeric measurements using IQR."""

import pandas as pd


def detect_outliers(frame: pd.DataFrame, multiplier: float = 1.5) -> pd.DataFrame:
    """Return IQR-based outlier statistics without modifying input data."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    if multiplier <= 0:
        raise ValueError("Multiplier must be greater than zero.")

    numeric_data = frame.select_dtypes(include="number")

    if numeric_data.empty:
        raise ValueError("No numeric columns found.")

    results = []

    for column in numeric_data.columns:
        values = numeric_data[column].dropna()

        if values.empty:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - multiplier * iqr
        upper_bound = q3 + multiplier * iqr

        outliers = values[
            (values < lower_bound) | (values > upper_bound)
        ]

        results.append({
            "column": column,
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
            "outlier_count": len(outliers),
            "outlier_percentage": len(outliers) / len(values) * 100,
        })

    return pd.DataFrame(results).set_index("column").round(2)


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()
    report = detect_outliers(dataset)

    print("\n========== AQUASENSE OUTLIER REPORT ==========")
    print(report.to_string())