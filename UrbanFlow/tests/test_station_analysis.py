
import pandas as pd

from src.station_analysis import coordinate_quality


def test_valid_coordinates():
    data = pd.DataFrame({
        "start_lat": [19.07],
        "start_lng": [72.87],
        "end_lat": [19.08],
        "end_lng": [72.88],
    })

    result = coordinate_quality(data)

    assert result["start"]["valid"] == 1
    assert result["start"]["missing"] == 0
    assert result["start"]["out_of_range"] == 0
    assert result["end"]["valid"] == 1


def test_missing_coordinates():
    data = pd.DataFrame({
        "start_lat": [None],
        "start_lng": [72.87],
        "end_lat": [19.08],
        "end_lng": [None],
    })

    result = coordinate_quality(data)

    assert result["start"]["missing"] == 1
    assert result["end"]["missing"] == 1


def test_out_of_range_coordinates():
    data = pd.DataFrame({
        "start_lat": [91],
        "start_lng": [72.87],
        "end_lat": [19.08],
        "end_lng": [181],
    })

    result = coordinate_quality(data)

    assert result["start"]["out_of_range"] == 1
    assert result["end"]["out_of_range"] == 1


def test_missing_end_coordinate_columns():
    data = pd.DataFrame({
        "start_lat": [19.07],
        "start_lng": [72.87],
    })

    result = coordinate_quality(data)

    assert result["start"]["valid"] == 1
    assert result["end"]["available"] is False


def test_mixed_coordinate_records():
    data = pd.DataFrame({
        "start_lat": [19.07, None, 91],
        "start_lng": [72.87, 72.87, 72.87],
        "end_lat": [19.08, 19.09, 19.10],
        "end_lng": [72.88, None, 181],
    })

    result = coordinate_quality(data)

    assert result["start"]["valid"] == 1
    assert result["start"]["missing"] == 1
    assert result["start"]["out_of_range"] == 1

    assert result["end"]["valid"] == 1
    assert result["end"]["missing"] == 1
    assert result["end"]["out_of_range"] == 1

def test_non_numeric_coordinates_are_reported_separately():
    data = pd.DataFrame({
        "start_lat": ["abc", "19.07"],
        "start_lng": ["72.87", "xyz"],
        "end_lat": ["19.08", "invalid"],
        "end_lng": ["72.88", "72.89"],
    })

    result = coordinate_quality(data)

    assert result["start"]["non_numeric"] == 2
    assert result["start"]["missing"] == 0
    assert result["end"]["non_numeric"] == 1
