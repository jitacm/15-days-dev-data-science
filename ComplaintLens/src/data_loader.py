"""Keep source strings intact until explicit conversion."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/consumer_complaints.csv"
COLUMNS = [
    "Date received",
    "Product",
    "Sub-product",
    "Issue",
    "Sub-issue",
    "Consumer complaint narrative",
    "Company public response",
    "Company",
    "State",
    "ZIP code",
    "Tags",
    "Submitted via",
    "Date sent to company",
    "Company response to consumer",
    "Timely response?",
    "Complaint ID",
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
