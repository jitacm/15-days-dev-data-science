import pandas as pd
import pytest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from company_outcome_analysis import load_data, company_summary, resolution_by_product


def sample_df():
    return pd.DataFrame({
        "Company": ["Bank A", "Bank A", "Bank B", "Bank B"],
        "Product": ["Credit card", "Credit card", "Mortgage", "Mortgage"],
        "Company response to consumer": [
            "Closed with monetary relief",
            "Closed with explanation",
            "Closed with explanation",
            "Closed with explanation",
        ],
        "Timely response?": ["Yes", "No", "No", "No"],
    })


def test_company_summary_rates():
    res = company_summary(sample_df(), min_complaints=2)
    assert len(res) == 2
    bank_b = res[res["Company"] == "Bank B"].iloc[0]
    assert bank_b["untimely_rate"] == 100.0
    assert bank_b["monetary_relief_rate"] == 0.0

    bank_a = res[res["Company"] == "Bank A"].iloc[0]
    assert bank_a["untimely_rate"] == 50.0
    assert bank_a["monetary_relief_rate"] == 50.0


def test_empty_df():
    empty = pd.DataFrame(columns=sample_df().columns)
    res = company_summary(empty)
    assert res.empty
    assert resolution_by_product(empty).empty


def test_missing_columns_raises(tmp_path):
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("Company,Product\nBank A,Loan\n")
    with pytest.raises(ValueError):
        load_data(bad_csv)
