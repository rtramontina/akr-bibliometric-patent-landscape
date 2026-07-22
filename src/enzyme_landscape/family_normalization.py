"""Patent-publication to family normalisation."""

from __future__ import annotations

from collections import defaultdict


def family_representatives(records: list[dict[str, str]], family_field: str = "simple_family_id") -> list[dict[str, str]]:
    grouped: dict[str, list[dict[str, str]]] = defaultdict(list)
    for record in records:
        family = record.get(family_field, "").strip()
        if not family:
            raise ValueError(f"Patent {record.get('publication_number', 'UNKNOWN')} lacks {family_field}")
        grouped[family].append(record)
    representatives: list[dict[str, str]] = []
    for family, members in sorted(grouped.items()):
        member = sorted(
            members,
            key=lambda row: (row.get("priority_date", "9999-99-99"), row.get("publication_number", "")),
        )[0]
        representatives.append({
            **member,
            family_field: family,
            "family_document_count": str(len(members)),
        })
    return representatives

