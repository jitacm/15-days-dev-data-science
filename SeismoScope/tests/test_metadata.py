import json

import pytest

from src.metadata import load_metadata


def test_load_valid_metadata(tmp_path):
    path = tmp_path / "snapshot.json"
    expected = {"retrieved_utc": "2026-12-29"}
    path.write_text(json.dumps(expected), encoding="utf-8")

    assert load_metadata(path) == expected


def test_missing_required_field(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps({"rows": 10}), encoding="utf-8")

    with pytest.raises(ValueError, match="retrieved_utc"):
        load_metadata(path)


def test_empty_retrieved_utc(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps({"retrieved_utc": ""}), encoding="utf-8")

    with pytest.raises(ValueError, match="retrieved_utc"):
        load_metadata(path)


def test_non_string_retrieved_utc(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps({"retrieved_utc": 20261229}), encoding="utf-8")

    with pytest.raises(ValueError, match="retrieved_utc"):
        load_metadata(path)


def test_metadata_must_be_json_object(tmp_path):
    path = tmp_path / "snapshot.json"
    path.write_text(json.dumps(["invalid", "metadata"]), encoding="utf-8")

    with pytest.raises(ValueError, match="JSON object"):
        load_metadata(path)