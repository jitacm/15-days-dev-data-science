import pandas as pd

MISSING_MARKERS = {"", "?", "none", "null", "nan"}


def audit_missing_values(df):
    total_rows = len(df)
    rows = []

    for col in df.columns:
        series = df[col].fillna("").astype(str).str.strip()
        is_missing = series.str.lower().isin(MISSING_MARKERS)
        missing_count = int(is_missing.sum())
        missing_pct = round((missing_count / total_rows) * 100, 2) if total_rows else 0.0

        rows.append({
            "column": col,
            "missing_count": missing_count,
            "present_count": total_rows - missing_count,
            "missing_pct": missing_pct,
        })

    result = pd.DataFrame(rows).sort_values(by="missing_pct", ascending=False)
    return result.reset_index(drop=True)


if __name__ == "__main__":
    data = pd.read_csv("data/raw/consumer_complaints.csv", dtype=str)
    print(f"Total rows: {len(data)}, Columns: {len(data.columns)}\n")
    summary = audit_missing_values(data)
    print(summary.to_string(index=False))
