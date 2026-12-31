from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _kmeans_numpy(
    coords: np.ndarray,
    n_clusters: int,
    max_iter: int = 100,
    random_state: int = 42,
) -> np.ndarray:
    """Lightweight K-Means clustering implemented in pure NumPy."""
    rng = np.random.default_rng(random_state)
    n_samples = coords.shape[0]
    k = min(n_clusters, n_samples)

    initial_idx = rng.choice(n_samples, size=k, replace=False)
    centroids = coords[initial_idx].copy()
    labels = np.zeros(n_samples, dtype=int)

    for _ in range(max_iter):
        dists = np.linalg.norm(
            coords[:, np.newaxis, :] - centroids[np.newaxis, :, :], axis=2
        )
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels

        for cid in range(k):
            members = coords[labels == cid]
            if len(members) > 0:
                centroids[cid] = members.mean(axis=0)

    return labels


def aggregate_stations(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate start stations with mean coordinates and trip counts."""
    data = df.copy()
    for col in ("start_lat", "start_lng"):
        data[col] = pd.to_numeric(data[col], errors="coerce")

    valid = data.dropna(subset=["start_station_name", "start_lat", "start_lng"]).copy()
    valid["start_station_name"] = valid["start_station_name"].astype(str).str.strip()
    valid = valid[valid["start_station_name"] != ""]
    valid = valid[(valid["start_lat"] != 0) & (valid["start_lng"] != 0)]

    stations = (
        valid.groupby("start_station_name", as_index=False)
        .agg(
            trip_count=("start_station_name", "count"),
            avg_lat=("start_lat", "mean"),
            avg_lng=("start_lng", "mean"),
        )
        .sort_values("trip_count", ascending=False)
        .reset_index(drop=True)
    )
    return stations


def cluster_stations(
    stations_df: pd.DataFrame, n_clusters: int = 5, random_state: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Cluster stations geographically using K-Means and build a zone summary."""
    if len(stations_df) == 0:
        raise ValueError("No valid stations available for clustering.")

    coords = stations_df[["avg_lat", "avg_lng"]].to_numpy(dtype=float)
    clustered = stations_df.copy()
    clustered["cluster_id"] = _kmeans_numpy(
        coords, n_clusters=n_clusters, random_state=random_state
    )

    total_trips = int(clustered["trip_count"].sum())
    summary = (
        clustered.groupby("cluster_id", as_index=False)
        .agg(
            station_count=("start_station_name", "count"),
            total_trips=("trip_count", "sum"),
            center_lat=("avg_lat", "mean"),
            center_lng=("avg_lng", "mean"),
        )
        .sort_values("total_trips", ascending=False)
        .reset_index(drop=True)
    )
    summary["trip_share_pct"] = summary["total_trips"].apply(
        lambda t: round((t / total_trips) * 100, 2) if total_trips > 0 else 0.0
    )
    summary["center_lat"] = summary["center_lat"].round(5)
    summary["center_lng"] = summary["center_lng"].round(5)
    return clustered, summary


def plot_station_clusters(
    clustered_df: pd.DataFrame, summary_df: pd.DataFrame, out_path: Path
) -> None:
    """Plot a geospatial scatter map of station clusters sized by trip volume."""
    fig, ax = plt.subplots(figsize=(9, 6.5))

    sizes = np.clip(
        clustered_df["trip_count"] / max(clustered_df["trip_count"].max(), 1) * 260,
        18,
        260,
    )
    scatter = ax.scatter(
        clustered_df["avg_lng"],
        clustered_df["avg_lat"],
        c=clustered_df["cluster_id"],
        s=sizes,
        cmap="tab10",
        alpha=0.78,
        edgecolors="white",
        linewidths=0.4,
    )

    ax.scatter(
        summary_df["center_lng"],
        summary_df["center_lat"],
        c="black",
        marker="X",
        s=140,
        label="Cluster Centroids",
    )

    ax.set_title("UrbanFlow Geospatial Station Clusters (K-Means)")
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.legend(loc="best")
    fig.colorbar(scatter, ax=ax, label="Cluster ID")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = project_root / "data" / "raw" / "citibike_trips.csv"
    out_dir = project_root / "data" / "processed"
    figures_dir = project_root / "reports" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(raw_path, dtype=str)
    stations = aggregate_stations(df)
    clustered, summary = cluster_stations(stations, n_clusters=5)

    summary_path = out_dir / "station_cluster_summary.csv"
    summary.to_csv(summary_path, index=False)

    fig_path = figures_dir / "station_clusters.png"
    plot_station_clusters(clustered, summary, fig_path)

    print("=== UrbanFlow Geospatial Station Clustering Summary ===")
    print(summary.to_string(index=False))
    print(f"\nSaved summary: {summary_path}")
    print(f"Saved figure:  {fig_path}")


if __name__ == "__main__":
    main()
