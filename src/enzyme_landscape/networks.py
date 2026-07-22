"""Transparent full-count co-occurrence edge construction."""

from __future__ import annotations

from collections import Counter
from itertools import combinations


def cooccurrence_edges(records: list[dict[str, str]], field: str, separator: str = ";") -> list[dict[str, str | int]]:
    counts: Counter[tuple[str, str]] = Counter()
    for record in records:
        terms = sorted({part.strip().lower() for part in record.get(field, "").split(separator) if part.strip()})
        counts.update(combinations(terms, 2))
    return [
        {"source": pair[0], "target": pair[1], "weight": weight}
        for pair, weight in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]

