"""Convert a CSV file with a header row into a JSON array."""

from __future__ import annotations

import csv
from pathlib import Path


def normalise_header(fieldnames):
    """Return unique, non-empty column names in file order."""
    cleaned = []
    seen = {}
    for index, raw in enumerate(fieldnames or []):
        name = (raw or "").strip()
        if not name:
            name = f"column_{index + 1}"
        count = seen.get(name, 0) + 1
        seen[name] = count
        if count > 1:
            name = f"{name}_{count}"
        cleaned.append(name)
    return cleaned


def read_csv(path, delimiter=","):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, delimiter=delimiter)
        header = normalise_header(next(reader))
        rows = [dict(zip(header, row)) for row in reader if row]
    return header, rows
