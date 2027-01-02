"""Load and validate snapshot metadata."""

import json
from pathlib import Path


def load_metadata(path: Path) -> dict:
    """Load snapshot metadata and validate required fields."""
    metadata = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(metadata, dict):
        raise ValueError("Snapshot metadata must be a JSON object.")

    retrieved_utc = metadata.get("retrieved_utc")
    if not isinstance(retrieved_utc, str) or not retrieved_utc.strip():
        raise ValueError(
            "Snapshot metadata requires a non-empty 'retrieved_utc' field."
        )

    return metadata