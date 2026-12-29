"""Compare developer studios that have enough titles for a fair comparison."""

import argparse

from src.load_data import load_dataset

COLUMNS = ["developer", "platform", "genre", "critic_score", "user_score", "global_sales"]


def _select(frame, column, choice):
    """Keep rows for one category, or list the valid names."""
    if choice is None:
        return frame
    names = frame[column].dropna().unique()
    matches = [name for name in names if name.casefold() == choice.strip().casefold()]
    if not matches:
        raise ValueError(f"Unknown {column} '{choice}'. Choose from: {', '.join(sorted(names))}")
    return frame[frame[column].isin(matches)]


def build_report(frame, min_titles=20, platform=None, genre=None):
    """Return a studio table and the counts needed to read it honestly.

    A median is left blank when fewer than min_titles titles have that score.
    """
    if min_titles < 1:
        raise ValueError("Minimum titles must be at least 1.")
    missing = [name for name in COLUMNS if name not in frame.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")

    titles = frame.drop_duplicates()
    removed = len(frame) - len(titles)
    titles = _select(_select(titles, "platform", platform), "genre", genre)
    studios = titles["developer"].fillna("Unknown").str.strip().rename("developer")
    table = titles.groupby(studios).agg(
        titles=("global_sales", "size"),
        critic_scored=("critic_score", "count"),
        critic_median=("critic_score", "median"),
        user_scored=("user_score", "count"),
        user_median=("user_score", "median"),
        median_sales=("global_sales", "median"),
        total_sales=("global_sales", "sum"),
    )
    kept = table[table["titles"] >= min_titles].copy()
    for score in ("critic", "user"):
        kept[f"{score}_median"] = kept[f"{score}_median"].where(kept[f"{score}_scored"] >= min_titles)
    kept = kept.reset_index().sort_values(
        ["median_sales", "developer"], ascending=[False, True], ignore_index=True)
    counts = {"duplicates_removed": removed, "titles": len(titles),
              "studios": len(table), "studios_left_out": len(table) - len(kept)}
    return kept, counts


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min-titles", type=int, default=20,
                        help="smallest sample to compare (default: 20)")
    parser.add_argument("--platform", help="use one platform, such as VR")
    parser.add_argument("--genre", help="use one genre, such as RPG")
    options = parser.parse_args(arguments)
    try:
        table, counts = build_report(load_dataset(), options.min_titles,
                                     options.platform, options.genre)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Cannot build report: {error}")
    print(f"Exact duplicate rows removed: {counts['duplicates_removed']}")
    print(f"Titles in this selection: {counts['titles']}")
    print(f"Studios with fewer than {options.min_titles} titles left out: "
          f"{counts['studios_left_out']} of {counts['studios']}")
    if table.empty:
        print("No studio has enough titles. Try a lower --min-titles.")
        return
    print("Synthetic data. Sales are in million copies, highest median first.\n")
    print(table.round({"critic_median": 1, "user_median": 2, "median_sales": 4,
                       "total_sales": 4}).to_string(index=False, na_rep="-"))


if __name__ == "__main__":
    main()
