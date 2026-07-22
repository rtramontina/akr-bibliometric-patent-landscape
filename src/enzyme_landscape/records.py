"""Record validation and conservative scholarly deduplication."""

from __future__ import annotations

import re
import unicodedata


def normalise_doi(value: str) -> str:
    value = (value or "").strip().lower()
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value)
    return value


def normalise_title(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def validate_records(records: list[dict[str, str]], required: tuple[str, ...]) -> list[str]:
    problems: list[str] = []
    for index, record in enumerate(records, start=2):
        for field in required:
            if not str(record.get(field, "")).strip():
                problems.append(f"row {index}: missing {field}")
    return problems


def deduplicate_scholarly(records: list[dict[str, str]]) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Deduplicate DOI, then stable ID, then exact normalised title/year.

    Uncertain fuzzy matches are deliberately not merged.
    """
    seen: dict[tuple[str, ...], int] = {}
    kept: list[dict[str, str]] = []
    report: list[dict[str, str]] = []
    for record in records:
        doi = normalise_doi(record.get("doi", ""))
        stable = record.get("source_id", "").strip()
        title_year = (normalise_title(record.get("title", "")), record.get("year", "").strip())
        if doi:
            key = ("doi", doi)
        elif stable:
            key = ("source_id", stable)
        else:
            key = ("title_year", *title_year)
        if key in seen:
            report.append({"excluded_source_id": stable, "kept_index": str(seen[key]), "rule": key[0]})
            continue
        seen[key] = len(kept)
        kept.append(record)
    return kept, report

