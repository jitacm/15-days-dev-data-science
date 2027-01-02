from pathlib import Path
import pandas as pd

REQUIRED_COLS = [
    "Company",
    "Product",
    "Company response to consumer",
    "Timely response?",
]


def load_data(csv_path):
    df = pd.read_csv(csv_path, low_memory=False)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def company_summary(df, min_complaints=5):
    if df.empty:
        return pd.DataFrame(
            columns=["Company", "total", "untimely_rate", "monetary_relief_rate"]
        )

    data = df.copy()
    data["Company"] = data["Company"].fillna("Unknown").str.strip()
    data["untimely"] = (
        data["Timely response?"].fillna("").str.strip().str.lower() == "no"
    )
    data["relief"] = (
        data["Company response to consumer"]
        .fillna("")
        .str.strip()
        .str.lower()
        .str.contains("monetary relief")
    )

    grp = data.groupby("Company").agg(
        total=("Company", "size"),
        untimely_rate=("untimely", "mean"),
        monetary_relief_rate=("relief", "mean"),
    )
    grp = grp[grp["total"] >= min_complaints].reset_index()
    grp["untimely_rate"] = (grp["untimely_rate"] * 100).round(2)
    grp["monetary_relief_rate"] = (grp["monetary_relief_rate"] * 100).round(2)
    return grp.sort_values(by=["untimely_rate", "total"], ascending=False)


def resolution_by_product(df, top_n=5):
    if df.empty:
        return pd.DataFrame()

    data = df.copy()
    data["Product"] = data["Product"].fillna("Unknown").str.strip()
    data["Company response to consumer"] = (
        data["Company response to consumer"].fillna("Unknown").str.strip()
    )

    top_products = data["Product"].value_counts().head(top_n).index
    sub = data[data["Product"].isin(top_products)]
    return pd.crosstab(sub["Product"], sub["Company response to consumer"])


if __name__ == "__main__":
    csv_file = Path("ComplaintLens/data/consumer_complaints.csv")
    df = load_data(csv_file)

    print("Top companies by untimely response rate (min 5 complaints):")
    print(company_summary(df, min_complaints=5).head(10).to_string(index=False))

    print("\nResolution breakdown for top products:")
    print(resolution_by_product(df, top_n=5).to_string())
