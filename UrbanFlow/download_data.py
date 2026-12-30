"""Run from the project root. Existing raw files are never replaced."""

from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone
import hashlib, json, shutil
import requests
from src.data_loader import RAW, load
from zipfile import ZipFile
from itertools import islice

URL = "https://s3.amazonaws.com/tripdata/202505-citibike-tripdata.zip"
SELECTION = "NYC May 2025 monthly ZIP. Read each CSV in filename order, keeping row 1 and every 60th row thereafter in each part. Preserve the header and original records."


def extract(source, target):
    """Prepare the documented selection, preserving source values."""
    with ZipFile(source) as z, target.open("wb") as out:
        for k, name in enumerate(
            sorted(
                x for x in z.namelist() if x.endswith(".csv") and not x.startswith("__")
            )
        ):
            with z.open(name) as rows:
                header = next(rows)
                if k == 0:
                    out.write(header)
                out.writelines(islice(rows, 0, None, 60))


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
        if meta.exists() and json.loads(meta.read_text())["sha256"] != info["sha256"]:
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
