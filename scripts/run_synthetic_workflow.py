#!/usr/bin/env python3
"""Run the auditable example workflow on CSV inputs."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from enzyme_landscape.evidence import validate_evidence_level
from enzyme_landscape.family_normalization import family_representatives
from enzyme_landscape.networks import cooccurrence_edges
from enzyme_landscape.records import deduplicate_scholarly, normalise_doi
from enzyme_landscape.temporal import annual_counts, category_counts

SCHOLARLY_FIELDS = ("source_id", "title", "year")
PATENT_FIELDS = ("publication_number", "simple_family_id", "priority_date", "evidence_level")


def validate_scholarly(row: dict[str, str]) -> None:
    year = row["year"].strip()
    if not re.fullmatch(r"[0-9]{4}", year) or year == "0000":
        raise ValueError(f"expected a four-digit year, got {year!r}")
    doi = row.get("doi", "").strip()
    if doi and not re.fullmatch(r"10\.[0-9]{4,9}/\S+", normalise_doi(doi)):
        raise ValueError(f"invalid DOI: {doi!r}")


def validate_patent(row: dict[str, str]) -> None:
    value = row["priority_date"]
    # The family selection step sorts dates lexically and requires this exact form.
    try:
        if date.fromisoformat(value).isoformat() != value:
            raise ValueError
    except ValueError:
        raise ValueError(f"invalid priority_date {value!r}, expected YYYY-MM-DD") from None
    validate_evidence_level(row["evidence_level"])


def read_csv(path: Path, required: tuple[str, ...], validate_row) -> list[dict[str, str]]:
    """Validate the CSV shape before mapping fields so no column can be lost."""
    records = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        try:
            header = [key.strip() for key in next(reader, [])]
            if not header or not all(header):
                raise ValueError("empty input or blank column header")
            if len(set(header)) != len(header):
                raise ValueError("duplicate column header")
            missing = [key for key in required if key not in header]
            if missing:
                raise ValueError(f"missing required columns: {', '.join(missing)}")
            for values in reader:
                if not values:  # Preserve DictReader's handling of blank lines.
                    continue
                if len(values) != len(header):
                    raise ValueError(f"expected {len(header)} fields, got {len(values)}")
                row = dict(zip(header, values))
                for key in required:
                    if not row[key].strip():
                        raise ValueError(f"missing {key}")
                if ";" in row.get("domain", ""):
                    raise ValueError("review domain: expected a single label without semicolons")
                validate_row(row)
                records.append(row)
        except (csv.Error, ValueError) as error:
            raise ValueError(f"{path}, line {reader.line_num or 1}: {error}") from None
    if not records:
        raise ValueError(f"{path}: no data rows")
    return records


def check_consistency(scholarly: list[dict[str, str]], patents: list[dict[str, str]]) -> None:
    """Stop for review before deduplication or family selection can hide conflicts."""
    by_source: dict[str, str] = {}
    for row in scholarly:
        source = row["source_id"].strip()
        doi = normalise_doi(row.get("doi", ""))
        previous = by_source.setdefault(source, doi)
        if previous != doi:
            reason = "conflicting DOIs" if previous and doi else "DOI present in only some records"
            raise ValueError(f"review source_id {source!r}: {reason}")

    publications: set[str] = set()
    assignments: dict[str, tuple[str, str]] = {}
    for row in patents:
        publication = row["publication_number"].strip()
        if publication in publications:
            raise ValueError(f"review duplicate publication_number {publication!r}")
        publications.add(publication)
        family = row["simple_family_id"].strip()
        domain = row.get("domain", "").strip()
        level = validate_evidence_level(row["evidence_level"])
        first_domain, first_level = assignments.setdefault(family, (domain, level))
        if first_domain != domain:
            raise ValueError(f"review simple_family_id {family!r}: inconsistent domain")
        if first_level != level:
            raise ValueError(f"review simple_family_id {family!r}: inconsistent evidence_level")


def write_csv(path: Path, rows: list[dict], fields: tuple[str, ...]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run(args: argparse.Namespace) -> None:
    scholarly = read_csv(args.scholarly, SCHOLARLY_FIELDS, validate_scholarly)
    patents = read_csv(args.patents, PATENT_FIELDS, validate_patent)
    check_consistency(scholarly, patents)
    unique_scholarly, exclusions = deduplicate_scholarly(scholarly)
    families = family_representatives(patents)
    outputs = {
        "scholarly_annual.csv": (annual_counts(unique_scholarly), ("year", "count")),
        "scholarly_domain.csv": (category_counts(unique_scholarly, "domain"), ("domain", "count")),
        "keyword_edges.csv": (cooccurrence_edges(unique_scholarly, "keywords"), ("source", "target", "weight")),
        "patent_families.csv": (families, tuple(families[0])),
        "patent_domain.csv": (category_counts(families, "domain"), ("domain", "count")),
        "scholarly_exclusions.csv": (exclusions, ("excluded_source_id", "kept_index", "rule")),
    }
    # Check every destination before writing anything, including hard links.
    for name in (*outputs, "manifest.json"):
        target = args.out / name
        if target.exists() and any(target.samefile(src) for src in (args.scholarly, args.patents)):
            raise ValueError(f"refusing to overwrite an input file: {target}")
    args.out.mkdir(parents=True, exist_ok=True)
    for name, (rows, fields) in outputs.items():
        write_csv(args.out / name, rows, fields)
    manifest = {
        "scholarly_input_records": len(scholarly),
        "scholarly_unique_records": len(unique_scholarly),
        "patent_input_documents": len(patents),
        "simple_patent_families": len(families),
        "warning": "Synthetic example; outputs do not describe a real enzyme field.",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scholarly", type=Path, required=True)
    parser.add_argument("--patents", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()

