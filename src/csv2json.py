"""Convert a CSV file with a header row into a JSON array."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

EXIT_OK = 0
EXIT_INPUT_ERROR = 2

_TRUE = {"true", "yes", "1"}
_FALSE = {"false", "no", "0"}
_NULL = {"", "null", "none"}


class ConversionError(Exception):
    """Raised when the CSV file cannot be parsed into records."""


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


def coerce_value(value):
    """Best-effort conversion of a CSV cell to a JSON scalar."""
    text = value.strip()
    lowered = text.lower()
    if lowered in _TRUE:
        return True
    if lowered in _FALSE:
        return False
    if lowered in _NULL:
        return None
    try:
        return int(text)
    except ValueError:
        pass
    try:
        return float(text)
    except ValueError:
        return value


def read_csv(path, delimiter=","):
    """Read the CSV at path and return the header plus one dict per row."""
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise ConversionError(f"cannot read {path}: {exc}") from exc
    with handle:
        reader = csv.reader(handle, delimiter=delimiter)
        try:
            header = normalise_header(next(reader))
        except StopIteration:
            raise ConversionError(f"{path} is empty") from None
        records = []
        for line_no, row in enumerate(reader, start=2):
            if not row or all(not cell.strip() for cell in row):
                continue
            if len(row) != len(header):
                raise ConversionError(
                    f"{path}:{line_no} has {len(row)} fields, expected {len(header)}"
                )
            records.append(dict(zip(header, row)))
    return header, records


def convert(records, *, typed=False):
    """Return the records as plain JSON-ready dicts."""
    if not typed:
        return [dict(record) for record in records]
    return [{key: coerce_value(value) for key, value in record.items()} for record in records]


def dump_json(records, indent=2):
    """Serialise records with a trailing newline so files stay diff friendly."""
    return json.dumps(records, indent=indent, ensure_ascii=False) + "\n"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(prog="csv2json", description=__doc__)
    parser.add_argument("source", type=Path, help="CSV file with a header row")
    parser.add_argument("--out", type=Path, help="write JSON here instead of stdout")
    parser.add_argument("--indent", type=int, default=2, help="JSON indent, 0 for compact")
    parser.add_argument("--delimiter", default=",", help="field separator, default comma")
    parser.add_argument("--typed", action="store_true", help="infer numbers, booleans and nulls")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.indent < 0:
        print("error: --indent must be zero or greater", file=sys.stderr)
        return EXIT_INPUT_ERROR
    if len(args.delimiter) != 1:
        print("error: --delimiter takes exactly one character", file=sys.stderr)
        return EXIT_INPUT_ERROR
    try:
        _, records = read_csv(args.source, args.delimiter)
    except ConversionError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return EXIT_INPUT_ERROR
    indent = None if args.indent == 0 else args.indent
    payload = dump_json(convert(records, typed=args.typed), indent=indent)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload, encoding="utf-8")
    else:
        sys.stdout.write(payload)
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
