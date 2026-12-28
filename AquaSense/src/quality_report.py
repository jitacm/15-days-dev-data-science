"""Generate a data quality summary for AquaSense datasets."""

import pandas as pd


def generate_quality_report(frame: pd.DataFrame) -> dict:
    """Return dataset-level and column-level quality statistics."""

    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if frame.empty:
        raise ValueError("Cannot generate a report for an empty dataset.")

    total_rows, total_columns = frame.shape
    total_cells = total_rows * total_columns

    missing_by_column = frame.isna().sum()
    duplicate_rows = int(frame.duplicated().sum())

    column_report = {}

    for column in frame.columns:
        missing = int(missing_by_column[column])

        column_report[column] = {
            "data_type": str(frame[column].dtype),
            "missing_values": missing,
            "missing_percentage": round(
                (missing / total_rows) * 100, 2
            ),
            "unique_values": int(frame[column].nunique()),
        }

    total_missing = int(missing_by_column.sum())

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "missing_cells": total_missing,
        "missing_percentage": round(
            (total_missing / total_cells) * 100, 2
        ),
        "duplicate_rows": duplicate_rows,
        "column_report": column_report,
    }


def print_quality_report(report: dict) -> None:
    """Display the quality report in a readable format."""

    print("\n========== AQUASENSE DATA QUALITY REPORT ==========")
    print(f"Total rows: {report['total_rows']}")
    print(f"Total columns: {report['total_columns']}")
    print(f"Total missing cells: {report['missing_cells']}")
    print(f"Missing percentage: {report['missing_percentage']}%")
    print(f"Duplicate rows: {report['duplicate_rows']}")

    print("\nColumn-wise quality:")
    summary = pd.DataFrame.from_dict(
        report["column_report"], orient="index"
    )
    print(summary.to_string())

    print("\n===================================================")


if __name__ == "__main__":
    from load_data import load_dataset

    dataset = load_dataset()
    report = generate_quality_report(dataset)
    print_quality_report(report)