from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd


RAW_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "raw" / "earthquakes.csv"


def load_sequence_catalog(csv_path: Path = RAW_DATA_PATH) -> pd.DataFrame:
    """Load earthquakes CSV with parsed UTC timestamps and numeric spatial/mag fields."""
    df = pd.read_csv(csv_path)
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce")
    for col in ["latitude", "longitude", "mag"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["time", "latitude", "longitude", "mag"]).sort_values("time").reset_index(drop=True)


def haversine_km(lat1: float, lon1: float, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    """Compute great-circle distance in kilometers between a point and arrays of points."""
    r = 6371.0
    phi1, phi2 = np.radians(lat1), np.radians(lat2)
    dphi = np.radians(lat2 - lat1)
    dlambda = np.radians(lon2 - lon1)
    a = np.sin(dphi / 2.0) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2.0) ** 2
    return 2.0 * r * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def detect_aftershock_sequences(
    df: pd.DataFrame,
    min_mainshock_mag: float = 6.0,
    window_days: float = 7.0,
    radius_km: float = 200.0,
) -> pd.DataFrame:
    """Detect potential aftershocks following major earthquakes within a time/distance window."""
    work = df.sort_values("time").reset_index(drop=True)
    mainshocks = work[work["mag"] >= min_mainshock_mag]
    rows: list[dict[str, object]] = []

    for _, ms in mainshocks.iterrows():
        t_start = ms["time"]
        t_end = t_start + pd.Timedelta(days=window_days)
        window = work[(work["time"] > t_start) & (work["time"] <= t_end) & (work["id"] != ms["id"])]
        if window.empty:
            count = 0
            max_after_mag = np.nan
        else:
            dists = haversine_km(
                float(ms["latitude"]),
                float(ms["longitude"]),
                window["latitude"].to_numpy(),
                window["longitude"].to_numpy(),
            )
            aftershocks = window[dists <= radius_km]
            count = int(len(aftershocks))
            max_after_mag = float(aftershocks["mag"].max()) if count > 0 else np.nan

        rows.append(
            {
                "mainshock_id": ms["id"],
                "mainshock_mag": float(ms["mag"]),
                "place": str(ms.get("place", "Unknown")),
                "aftershock_count": count,
                "max_aftershock_mag": round(max_after_mag, 2) if pd.notna(max_after_mag) else np.nan,
            }
        )

    result = pd.DataFrame(rows)
    if not result.empty:
        result = result.sort_values(["aftershock_count", "mainshock_mag"], ascending=[False, False]).reset_index(drop=True)
    return result


def analyze_interevent_times(df: pd.DataFrame) -> dict[str, float | int]:
    """Compute summary statistics of elapsed time (minutes) between consecutive events."""
    times = df["time"].dropna().sort_values()
    if len(times) < 2:
        return {"pairs": 0, "median_min": 0.0, "mean_min": 0.0, "min_min": 0.0, "max_min": 0.0}

    diffs_min = times.diff().dropna().dt.total_seconds() / 60.0
    return {
        "pairs": int(len(diffs_min)),
        "median_min": round(float(diffs_min.median()), 2),
        "mean_min": round(float(diffs_min.mean()), 2),
        "min_min": round(float(diffs_min.min()), 2),
        "max_min": round(float(diffs_min.max()), 2),
    }


def top_burst_days(df: pd.DataFrame, top_n: int = 8) -> pd.DataFrame:
    """Rank UTC dates with the highest earthquake counts."""
    work = df.dropna(subset=["time", "mag"]).copy()
    work["utc_date"] = work["time"].dt.strftime("%Y-%m-%d")
    summary = (
        work.groupby("utc_date")
        .agg(
            event_count=("id", "count"),
            mean_mag=("mag", "mean"),
            max_mag=("mag", "max"),
        )
        .reset_index()
        .sort_values(["event_count", "max_mag"], ascending=[False, False])
        .head(top_n)
        .reset_index(drop=True)
    )
    summary["mean_mag"] = summary["mean_mag"].round(3)
    return summary


def main() -> None:
    df = load_sequence_catalog()
    seq_df = detect_aftershock_sequences(df, min_mainshock_mag=6.0, window_days=7.0, radius_km=200.0)
    timing = analyze_interevent_times(df)
    burst_df = top_burst_days(df, top_n=8)

    print(f"Loaded {len(df):,} records")
    print("\n--- Top Potential Aftershock Sequences (M >= 6.0, 7d, 200km) ---")
    print(seq_df.head(8).to_string(index=False))
    print("\n--- Inter-event Waiting Times (minutes) ---")
    for k, v in timing.items():
        print(f"  {k}: {v}")
    print("\n--- Top Seismic Burst Days (UTC) ---")
    print(burst_df.to_string(index=False))


if __name__ == "__main__":
    main()
