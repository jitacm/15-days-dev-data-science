"""Print the unfiltered snapshot summary."""

from src.data_loader import load
from src.preprocessing import clean
from src.complaint_analysis import summary

if __name__ == "__main__":
    try:
        raw = load()
        d = clean(raw)
        print("ComplaintLens", raw.shape, d.date.min(), d.date.max())
        for key, value in summary(d).items():
            print(key, value)
    except (OSError, ValueError) as error:
        raise SystemExit(
            f"{error}. Check data/raw and run python download_data.py."
        ) from error
