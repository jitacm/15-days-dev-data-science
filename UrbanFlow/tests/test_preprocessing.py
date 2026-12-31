
import numpy as np
import pandas as pd

from src.preprocessing import clean


def sample_data():
    return pd.DataFrame({
        "started_at": ["2025-05-01T10:00:00"],
        "ended_at": ["2025-05-01T10:10:00"],
        "start_lat": ["91"],
        "start_lng": ["181"],
    })


def test_out_of_range_coordinates_become_missing():
    result = clean(sample_data())

    assert pd.isna(result.loc[0, "start_lat"])
    assert pd.isna(result.loc[0, "start_lng"])


def test_valid_coordinates_are_preserved():
    data = sample_data()
    data["start_lat"] = ["19.0760"]
    data["start_lng"] = ["72.8777"]

    result = clean(data)

    assert result.loc[0, "start_lat"] == 19.0760
    assert result.loc[0, "start_lng"] == 72.8777


def test_negative_out_of_range_coordinates_become_missing():
    data = sample_data()
    data["start_lat"] = ["-91"]
    data["start_lng"] = ["-181"]

    result = clean(data)

    assert pd.isna(result.loc[0, "start_lat"])
    assert pd.isna(result.loc[0, "start_lng"])


def test_zero_duration_trip_remains_valid():
    data = sample_data()
    data["ended_at"] = data["started_at"]

    result = clean(data)

    assert result.loc[0, "status"] == "Valid"
    assert result.loc[0, "minutes"] == 0


def test_invalid_coordinate_strings_become_missing():
    data = sample_data()
    data["start_lat"] = ["invalid"]
    data["start_lng"] = ["invalid"]

    result = clean(data)

    assert pd.isna(result.loc[0, "start_lat"])
    assert pd.isna(result.loc[0, "start_lng"])

def test_ending_coordinates_are_validated():
    data = sample_data()
    data["end_lat"] = ["91"]
    data["end_lng"] = ["181"]

    result = clean(data)

    assert pd.isna(result.loc[0, "end_lat"])
    assert pd.isna(result.loc[0, "end_lng"])


def test_valid_ending_coordinates_are_preserved():
    data = sample_data()
    data["end_lat"] = ["19.08"]
    data["end_lng"] = ["72.88"]

    result = clean(data)

    assert result.loc[0, "end_lat"] == 19.08
    assert result.loc[0, "end_lng"] == 72.88
