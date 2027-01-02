from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


RAW_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"


def load_magnitudes(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load earthquakes CSV with numeric magnitude and error fields."""
    df = pd.read_csv(csv_path)
    for col in ["mag", "magError", "magNst"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def compare_magtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Compare event counts, magnitude stats, and errors across magType scales."""
    work = df.dropna(subset=["mag"]).copy()
    work["magType"] = work["magType"].fillna("unknown").astype(str)
    summary = (
        work.groupby("magType")
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            median_mag=("mag", "median"),
            max_mag=("mag", "max"),
            mean_mag_error=("magError", "mean"),
        )
        .reset_index()
        .sort_values("event_count", ascending=False)
        .reset_index(drop=True)
    )
    for col in ["mean_mag", "median_mag", "mean_mag_error"]:
        summary[col] = summary[col].round(3)
    return summary


def estimate_mc_maxc(df: pd.DataFrame, bin_width: float = 0.1) -> float:
    """Estimate magnitude of completeness (Mc) using the MAXC (peak bin) method."""
    mags = df["mag"].dropna().to_numpy()
    if mags.size == 0:
        return 0.0
    bins = np.round(np.floor(np.round(mags / bin_width, 6)) * bin_width, 2)

    counts = pd.Series(bins).value_counts()
    return float(counts.index[0])



def estimate_b_value(
    df: pd.DataFrame, mc: float | None = None, bin_width: float = 0.1
) -> dict[str, float | int]:
    """
    Estimate Gutenberg-Richter b-value using Aki's maximum-likelihood formula:
    b = log10(e) / (mean_mag - (mc - bin_width / 2))
    """
    mags = df["mag"].dropna()
    if mags.empty:
        return {"mc": 0.0, "n_events": 0, "b_value": 0.0, "b_std_error": 0.0}

    threshold = estimate_mc_maxc(df, bin_width=bin_width) if mc is None else float(mc)
    subset = mags[mags >= threshold]
    n = int(subset.size)
    if n == 0:
        return {"mc": round(threshold, 2), "n_events": 0, "b_value": 0.0, "b_std_error": 0.0}

    denom = float(subset.mean()) - (threshold - bin_width / 2.0)
    if denom <= 0:
        return {"mc": round(threshold, 2), "n_events": n, "b_value": 0.0, "b_std_error": 0.0}

    b_val = float(np.log10(np.e) / denom)
    std_err = float(b_val / np.sqrt(n))
    return {
        "mc": round(threshold, 2),
        "n_events": n,
        "b_value": round(b_val, 3),
        "b_std_error": round(std_err, 3),
    }


def main() -> None:
    df = load_magnitudes()
    magtype_df = compare_magtypes(df)
    mc = estimate_mc_maxc(df)
    b_stats = estimate_b_value(df, mc=mc)

    print(f"Loaded {len(df):,} records")
    print("\n--- Magnitude Scale (magType) Comparison ---")
    print(magtype_df.head(8).to_string(index=False))
    print("\n--- Gutenberg-Richter b-value & Completeness (Mc) ---")
    for k, v in b_stats.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
