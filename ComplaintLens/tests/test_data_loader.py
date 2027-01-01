"""Local schema checks require no network."""

import pytest
from src.data_loader import load, COLUMNS, RAW
from hashlib import sha256


import json
import csv
import download_data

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

def test_acquire_recreates_missing_metadata(tmp_path, monkeypatch):
    raw = tmp_path / "data" / "raw" / "consumer_complaints.csv"
    raw.parent.mkdir(parents=True)

    with raw.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerow({column: "sample" for column in COLUMNS})

    monkeypatch.setattr(download_data, "RAW", raw)

    meta = raw.parents[1] / "metadata" / "snapshot.json"

    assert not meta.exists()

    download_data.acquire()

    assert meta.exists()

    info = json.loads(meta.read_text())
    assert info["rows"] == 1
    assert info["columns"] == len(COLUMNS)
    assert info["sha256"] == sha256(raw.read_bytes()).hexdigest()

def test_acquire_rejects_hash_mismatch(tmp_path, monkeypatch):
    raw = tmp_path / "data" / "raw" / "consumer_complaints.csv"
    raw.parent.mkdir(parents=True)

    with raw.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerow({column: "sample" for column in COLUMNS})

    monkeypatch.setattr(download_data, "RAW", raw)

    meta = raw.parents[1] / "metadata" / "snapshot.json"
    meta.parent.mkdir(parents=True)
    meta.write_text(json.dumps({"sha256": "incorrect-hash"}))

    with pytest.raises(ValueError, match="Snapshot differs from metadata"):
        download_data.acquire()