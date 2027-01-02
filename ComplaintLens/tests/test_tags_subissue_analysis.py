import pandas as pd
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tags_subissue_analysis import load_data, tag_group_summary, top_subissues


def sample_df():
    return pd.DataFrame({
        "Product": ["Credit card", "Credit card", "Mortgage", "Mortgage"],
        "Sub-issue": ["Late fee", "Late fee", "Billing error", ""],
        "Tags": ["Older American", "Older American", None, "Servicemember"],
        "Company response to consumer": [
            "Closed with monetary relief",
            "Closed with explanation",
            "Closed with explanation",
            "Untimely response",
        ],
        "Timely response?": ["Yes", "Yes", "No", "No"],
    })


def test_tag_group_summary_rates():
    res = tag_group_summary(sample_df())
    older = res[res["tag_group"] == "Older American"].iloc[0]
    assert older["total"] == 2
    assert older["untimely_rate"] == 0.0
    assert older["monetary_relief_rate"] == 50.0

    untagged = res[res["tag_group"] == "Untagged"].iloc[0]
    assert untagged["untimely_rate"] == 100.0


def test_top_subissues():
    res = top_subissues(sample_df(), top_n=2)
    assert len(res) == 2
    assert res.iloc[0]["Sub-issue"] == "Late fee"
    assert res.iloc[0]["count"] == 2


def test_empty_and_missing_cols(tmp_path):
    empty = pd.DataFrame(columns=sample_df().columns)
    assert tag_group_summary(empty).empty
    assert top_subissues(empty).empty

    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Product,Tags\nLoan,Older American\n")
    with pytest.raises(ValueError):
        load_data(bad_csv)
