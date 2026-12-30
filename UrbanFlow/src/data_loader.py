"""Keep source strings intact until explicit conversion."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/citibike_trips.csv"
COLUMNS = [
    "ride_id",
    "rideable_type",
    "started_at",
    "ended_at",
    "start_station_name",
    "start_station_id",
    "end_station_name",
    "end_station_id",
    "start_lat",
    "start_lng",
    "end_lat",
    "end_lng",
    "member_casual",
]


def load(path: Path = RAW) -> pd.DataFrame:
    """Reject empty files and report schema drift before analysis."""
    frame = pd.read_csv(
        path, sep=",", dtype="string", keep_default_na=False, encoding="utf-8-sig"
    )
    missing = set(COLUMNS) - set(frame)
    if missing or frame.empty:
        raise ValueError(f"Empty dataset or missing fields {sorted(missing)}")
    return frame
