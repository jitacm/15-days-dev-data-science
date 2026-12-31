"""Local schema checks require no network."""

import pytest
from src.data_loader import load, COLUMNS, RAW
from hashlib import sha256
import json


def test_bad_header(tmp_path):
    path = tmp_path / "wrong.csv"
    path.write_text("other\n1\n")
    with pytest.raises(ValueError):
        load(path)


def test_empty(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("")
    with pytest.raises(ValueError):
        load(path)


def test_snapshot():
    meta = json.loads((RAW.parents[1] / "metadata/snapshot.json").read_text())
    frame = load()
    assert list(frame) == COLUMNS
    assert frame.shape == (meta["rows"], meta["columns"])
    assert sha256(RAW.read_bytes()).hexdigest() == meta["sha256"]
