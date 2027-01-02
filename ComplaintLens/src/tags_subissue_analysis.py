from pathlib import Path
import pandas as pd

REQUIRED_COLS = [
    "Product",
    "Sub-issue",
    "Tags",
    "Company response to consumer",
    "Timely response?",
]


def load_data(csv_path):
    df = pd.read_csv(csv_path, low_memory=False)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    return df


def tag_group_summary(df):
    if df.empty:
        return pd.DataFrame(
            columns=["tag_group", "total", "untimely_rate", "monetary_relief_rate"]
        )

    data = df.copy()
    data["tag_group"] = data["Tags"].fillna("Untagged").str.strip()
    data.loc[data["tag_group"] == "", "tag_group"] = "Untagged"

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

    grp = data.groupby("tag_group").agg(
        total=("tag_group", "size"),
        untimely_rate=("untimely", "mean"),
        monetary_relief_rate=("relief", "mean"),
    ).reset_index()

    grp["untimely_rate"] = (grp["untimely_rate"] * 100).round(2)
    grp["monetary_relief_rate"] = (grp["monetary_relief_rate"] * 100).round(2)
    return grp.sort_values(by="total", ascending=False)


def top_subissues(df, top_n=10):
    if df.empty:
        return pd.DataFrame(columns=["Product", "Sub-issue", "count"])

    data = df.copy()
    data["Product"] = data["Product"].fillna("Unknown").str.strip()
    data["Sub-issue"] = data["Sub-issue"].fillna("Not specified").str.strip()
    data.loc[data["Sub-issue"] == "", "Sub-issue"] = "Not specified"

    counts = (
        data.groupby(["Product", "Sub-issue"])
        .size()
        .reset_index(name="count")
        .sort_values(by="count", ascending=False)
    )
    return counts.head(top_n)


if __name__ == "__main__":
    csv_file = Path("ComplaintLens/data/consumer_complaints.csv")
    df = load_data(csv_file)

    print("Outcomes by consumer tag group:")
    print(tag_group_summary(df).to_string(index=False))

    print("\nTop sub-issues across products:")
    print(top_subissues(df, top_n=10).to_string(index=False))
