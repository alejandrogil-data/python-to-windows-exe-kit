"""The stand-in for 'your script': a small CSV job with a plain-Python function and a command-line entry point.

Keeping the logic in a function (process_csv) is what lets the window call it directly; the CLI below still works.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def process_csv(input_path: str, output_path: str, min_rows: int = 1, verbose: bool = False) -> dict:
    src = Path(input_path)
    if not src.is_file():
        raise FileNotFoundError(f"Input file not found: {src}")
    with src.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if len(rows) < min_rows:
        raise ValueError(f"Only {len(rows)} rows; at least {min_rows} required")
    kept = [r for r in rows if any((v or "").strip() for v in r.values())]  # drop blank lines
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        w.writeheader()
        w.writerows(kept)
    if verbose:
        print(f"read {len(rows)} rows from {src.name}, kept {len(kept)}")
    return {"rows_in": len(rows), "rows_out": len(kept)}


def main(argv=None):
    p = argparse.ArgumentParser(description="Copy a CSV without blank rows.")
    p.add_argument("input_csv")
    p.add_argument("output_csv")
    p.add_argument("--min-rows", type=int, default=1)
    p.add_argument("--verbose", action="store_true")
    a = p.parse_args(argv)
    stats = process_csv(a.input_csv, a.output_csv, a.min_rows, a.verbose)
    print(stats)


if __name__ == "__main__":
    main()
