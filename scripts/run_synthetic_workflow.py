#!/usr/bin/env python3
"""Run the auditable example workflow on CSV inputs."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from enzyme_landscape.evidence import validate_evidence_level
from enzyme_landscape.family_normalization import family_representatives
from enzyme_landscape.networks import cooccurrence_edges
from enzyme_landscape.records import deduplicate_scholarly, validate_records
from enzyme_landscape.temporal import annual_counts, category_counts


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0]) if rows else ["empty"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scholarly", type=Path, required=True)
    parser.add_argument("--patents", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    scholarly = read_csv(args.scholarly)
    patents = read_csv(args.patents)
    problems = validate_records(scholarly, ("source_id", "title", "year"))
    problems += validate_records(patents, ("publication_number", "simple_family_id", "priority_date", "evidence_level"))
    for patent in patents:
        try:
            validate_evidence_level(patent["evidence_level"])
        except ValueError as error:
            problems.append(str(error))
    if problems:
        raise SystemExit("\n".join(problems))

    unique_scholarly, exclusions = deduplicate_scholarly(scholarly)
    families = family_representatives(patents)
    outputs = {
        "scholarly_annual.csv": annual_counts(unique_scholarly),
        "scholarly_domain.csv": category_counts(unique_scholarly, "domain"),
        "keyword_edges.csv": cooccurrence_edges(unique_scholarly, "keywords"),
        "patent_families.csv": families,
        "patent_domain.csv": category_counts(families, "domain"),
        "scholarly_exclusions.csv": exclusions,
    }
    for name, rows in outputs.items():
        write_csv(args.out / name, rows)
    manifest = {
        "scholarly_input_records": len(scholarly),
        "scholarly_unique_records": len(unique_scholarly),
        "patent_input_documents": len(patents),
        "simple_patent_families": len(families),
        "warning": "Synthetic example; outputs do not describe a real enzyme field.",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

