"""Keep source strings intact until explicit conversion."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/household_power_consumption.txt"
COLUMNS = [
    "Date",
    "Time",
    "Global_active_power",
    "Global_reactive_power",
    "Voltage",
    "Global_intensity",
    "Sub_metering_1",
    "Sub_metering_2",
    "Sub_metering_3",
]


def load(path: Path = RAW) -> pd.DataFrame:
    """Reject empty files and report schema drift before analysis."""
    frame = pd.read_csv(
        path, sep=";", dtype="string", keep_default_na=False, encoding="utf-8-sig"
    )
    missing = set(COLUMNS) - set(frame)
    if missing or frame.empty:
        raise ValueError(f"Empty dataset or missing fields {sorted(missing)}")
    return frame
