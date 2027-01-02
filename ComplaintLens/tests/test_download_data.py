
import json

import pytest

import download_data


@pytest.fixture
def snapshot_files(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    raw_dir = data_dir / "raw"
    metadata_dir = data_dir / "metadata"

    raw_dir.mkdir(parents=True)
    metadata_dir.mkdir(parents=True)

    raw = raw_dir / "consumer_complaints.csv"
    meta = metadata_dir / "snapshot.json"

    raw.write_bytes(b"original snapshot")

    monkeypatch.setattr(download_data, "RAW", raw)
    monkeypatch.setattr(
        download_data,
        "manifest",
        lambda path: {"sha256": "expected-hash", "rows": 1},
    )

    return raw, meta


def test_acquire_reuses_valid_metadata(snapshot_files):
    raw, meta = snapshot_files
    meta.write_text(
        json.dumps({"sha256": "expected-hash"}),
        encoding="utf-8",
    )

    download_data.acquire()

    assert raw.read_bytes() == b"original snapshot"


def test_acquire_rejects_malformed_metadata(snapshot_files):
    raw, meta = snapshot_files
    meta.write_text("{invalid json", encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid snapshot metadata"):
        download_data.acquire()

    assert raw.read_bytes() == b"original snapshot"


def test_acquire_rejects_missing_sha256(snapshot_files):
    raw, meta = snapshot_files
    meta.write_text(json.dumps({"rows": 1}), encoding="utf-8")

    with pytest.raises(ValueError, match="sha256"):
        download_data.acquire()

    assert raw.read_bytes() == b"original snapshot"


@pytest.mark.parametrize("value", ["", None, 123])
def test_acquire_rejects_invalid_sha256(snapshot_files, value):
    raw, meta = snapshot_files
    meta.write_text(json.dumps({"sha256": value}), encoding="utf-8")

    with pytest.raises(ValueError, match="sha256"):
        download_data.acquire()

    assert raw.read_bytes() == b"original snapshot"


def test_acquire_rejects_hash_mismatch(snapshot_files):
    raw, meta = snapshot_files
    meta.write_text(
        json.dumps({"sha256": "different-hash"}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Snapshot differs from metadata"):
        download_data.acquire()

    assert raw.read_bytes() == b"original snapshot"

def test_acquire_downloads_when_raw_file_is_missing(
    snapshot_files, monkeypatch
):
    raw, meta = snapshot_files
    raw.unlink()

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def raise_for_status(self):
            pass

        def iter_content(self, chunk_size):
            yield b"fake zip content"

    monkeypatch.setattr(
        download_data.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(),
    )

    def fake_extract(source, target):
        target.write_bytes(b"new snapshot")

    monkeypatch.setattr(download_data, "extract", fake_extract)

    monkeypatch.setattr(
        download_data,
        "manifest",
        lambda path: {
            "sha256": "new-hash",
            "rows": 1,
            "columns": 1,
            "bytes": path.stat().st_size,
        },
    )

    download_data.acquire()

    assert raw.read_bytes() == b"new snapshot"
    assert json.loads(meta.read_text(encoding="utf-8"))["sha256"] == "new-hash"