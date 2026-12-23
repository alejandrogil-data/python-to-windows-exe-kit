"""Plumbing shared by the window and the tests: value conversion, print() capture, field validation. No tkinter here."""
from __future__ import annotations

import io
import queue

KINDS = {"file", "save", "folder", "text", "int", "float", "bool"}


def coerce(kind: str, raw):
    """Convert a field's raw widget value to the type run_job expects."""
    if kind not in KINDS:
        raise ValueError(f"unknown field kind {kind!r}")
    if kind == "int":
        return int(str(raw).strip())
    if kind == "float":
        return float(str(raw).replace(",", ".").strip())
    if kind == "bool":
        return bool(raw)
    return str(raw).strip()


def validate_fields(fields) -> None:
    """Fail early (at import time in tests, at startup in the app) if FIELDS is malformed."""
    keys = [f[0] for f in fields]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate keys in FIELDS")
    for key, label, kind, default in fields:
        coerce(kind, default)  # every default must convert to its own kind


def collect_values(fields, getter) -> dict:
    """getter(key) -> raw value; returns {key: converted value}. Raises ValueError with the field's label."""
    out = {}
    for key, label, kind, _default in fields:
        try:
            out[key] = coerce(kind, getter(key))
        except ValueError as e:
            raise ValueError(f"{label}: {e}") from e
    return out


class QueueWriter(io.TextIOBase):
    """A file-like object that forwards print() output to the UI thread through a queue."""

    def __init__(self, q: "queue.Queue[str]"):
        self.q = q

    def write(self, s: str) -> int:
        if s:
            self.q.put(s)
        return len(s)

    def flush(self) -> None:
        pass
