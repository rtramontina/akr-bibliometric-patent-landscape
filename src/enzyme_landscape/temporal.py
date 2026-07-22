"""Deterministic annual and domain summaries."""

from __future__ import annotations

from collections import Counter


def annual_counts(records: list[dict[str, str]], year_field: str = "year") -> list[dict[str, str | int]]:
    counts = Counter(record.get(year_field, "").strip() for record in records)
    return [{"year": year, "count": counts[year]} for year in sorted(counts) if year]


def category_counts(records: list[dict[str, str]], field: str) -> list[dict[str, str | int]]:
    counts = Counter(record.get(field, "UNCLASSIFIED").strip() or "UNCLASSIFIED" for record in records)
    return [{field: key, "count": value} for key, value in sorted(counts.items(), key=lambda item: (-item[1], item[0]))]

