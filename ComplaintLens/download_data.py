"""Run from the project root. Existing raw files are never replaced."""

from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
import hashlib, json, shutil
import requests
from src.data_loader import RAW, load
from zipfile import ZipFile
from itertools import islice
from io import TextIOWrapper
import csv

URL = "https://files.consumerfinance.gov/f/documents/CCDB_Export_15_January_2026_through_February_2026.zip"
SELECTION = "CFPB [narrative archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/), January and February 2026 ZIP. Keep the first record then every 40th record in export order. CSV quoting is serialized again without changing field values."


def extract(source, target):
    """Prepare the documented selection, preserving source values."""
    with ZipFile(source) as z, z.open(
        next(x for x in z.namelist() if x.endswith(".csv"))
    ) as stream, TextIOWrapper(
        stream, encoding="utf-8-sig", newline=""
    ) as f, target.open(
        "w", newline="", encoding="utf8"
    ) as out:
        rows = csv.reader(f)
        writer = csv.writer(out)
        writer.writerow(next(rows))
        writer.writerows(islice(rows, 0, None, 40))


def manifest(path):
    """Measure the local snapshot without guessing its size."""
    frame = load(path)
    return dict(
        url=URL,
        selection=SELECTION,
        retrieved_utc=datetime.now(timezone.utc).date().isoformat(),
        rows=len(frame),
        columns=len(frame.columns),
        bytes=path.stat().st_size,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
    )


def acquire():
    RAW.parent.mkdir(exist_ok=True, parents=True)
    meta = RAW.parents[1] / "metadata/snapshot.json"
    if RAW.exists():
        info = manifest(RAW)

        if meta.exists():
            try:
                metadata = json.loads(meta.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, UnicodeDecodeError) as error:
                raise ValueError(
                    f"Invalid snapshot metadata at {meta}: expected valid JSON."
                ) from error

            if (
                not isinstance(metadata, dict)
                or not isinstance(metadata.get("sha256"), str)
                or not metadata["sha256"].strip()
            ):
                raise ValueError(
                    f"Invalid snapshot metadata at {meta}: "
                    "expected a non-empty 'sha256' string."
                )

            if metadata["sha256"] != info["sha256"]:
                raise ValueError(
                    "Snapshot differs from metadata. Preserve it and inspect before use."
                )

        print("Reusing", RAW, info["rows"])
        return
    with TemporaryDirectory(dir=RAW.parent) as folder:
        source = Path(folder) / "response"
        target = Path(folder) / "selection"
        with requests.get(URL, stream=True, timeout=(20, 240)) as response, source.open(
            "wb"
        ) as out:
            response.raise_for_status()
            for block in response.iter_content(1024**2):
                out.write(block)
        extract(source, target)
        info = manifest(target)
        with RAW.open("xb") as dest, target.open("rb") as data:
            shutil.copyfileobj(data, dest)
        meta.parent.mkdir(exist_ok=True, parents=True)
        meta.write_text(json.dumps(info, indent=2))
        print(info)


if __name__ == "__main__":
    try:
        acquire()
    except Exception as error:
        raise SystemExit(
            f"Acquisition failed: {error}. Check connectivity, source format and disk space."
        ) from error
