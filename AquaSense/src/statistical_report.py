"""Generate descriptive statistics for AquaSense measurements."""

import pandas as pd


def generate_statistical_report(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate descriptive statistics for numeric columns."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot analyze an empty dataset.")

    numeric_data = frame.select_dtypes(include="number")

    if numeric_data.empty:
        raise ValueError("No numeric columns found.")

    report = numeric_data.describe().T

    report["missing_values"] = numeric_data.isna().sum()
    report["median"] = numeric_data.median()
    report["skewness"] = numeric_data.skew()

    return report.round(2)


def print_statistical_report(report: pd.DataFrame) -> None:
    """Print the statistical report."""

    print("\n========== AQUASENSE STATISTICAL REPORT ==========")
    print(report.to_string())
    print("\n==================================================")


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()
    report = generate_statistical_report(dataset)
    print_statistical_report(report)