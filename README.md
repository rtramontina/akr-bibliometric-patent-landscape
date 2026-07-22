# Enzyme-superfamily bibliometric and patent landscapes

This repository provides a reproducible and adaptable workflow for mapping
scholarly and patent landscapes of enzyme superfamilies. It was developed for
an aldo–keto reductase (AKR) study, but the redistributable example contains only
synthetic records and generic templates.

## What the workflow does

1. records exact scholarly and patent queries;
2. validates required fields without silently dropping records;
3. deduplicates scholarly records by DOI, stable identifier, then title/year;
4. normalises patent publications into user-supplied family identifiers;
5. builds term co-occurrence and collaboration edge lists;
6. summarises temporal and thematic activity;
7. classifies patent relevance and disclosed evidence on an E0–E5 ladder;
8. exports machine-readable tables, validation reports and figure inputs;
9. audits cited Zotero items and stable patent representatives.

The workflow describes indexed documents and patent disclosures. It does not
prove enzyme identity, catalytic activity, causal knowledge transfer, legal
validity, freedom to operate, commercial adoption or industrial performance.

## Quick start with synthetic data

```bash
python3 scripts/run_synthetic_workflow.py \
  --scholarly examples/synthetic/scholarly_records.csv \
  --patents examples/synthetic/patent_records.csv \
  --out results/synthetic
python3 -m unittest discover -s tests -v
```

The script uses only the Python standard library. Optional plotting and
notebook dependencies are pinned in `requirements-lock.txt`.

Continuous-integration configuration is intentionally not included in the
initial private release because the publishing credential was not authorised
to manage GitHub Actions workflows. The documented test commands are the
release gate and can be added to institutional CI without changing the code.

## Repository map

- `queries/`: versioned scholarly and patent query templates;
- `schemas/`: input contracts and data dictionaries;
- `src/enzyme_landscape/`: validation, deduplication, networks, temporal
  summaries, family normalisation and evidence taxonomy;
- `workflow/Snakefile`: example raw-to-derived orchestration;
- `figures/`: reusable R figure template;
- `examples/synthetic/`: fictitious, redistributable test records;
- `examples/expected/`: deterministic expected outputs;
- `docs/`: adaptation, licensing, responsible-use and reproducibility notes;
- `zotero/`: cited-only export and audit templates.

## Data boundary

This repository does **not** contain raw Web of Science, Scopus or Lens
exports, full patent text, publisher PDFs, copyrighted articles, API tokens,
private correspondence or an unpublished manuscript. Authorised users must
retrieve source records under their own institutional or subscription terms.
See [data governance](docs/data_governance.md) and
[data availability](docs/code_and_data_availability.md).

## Attribution

Where Lens-derived metadata are used, cite The Lens and follow its current
terms and attribution guidance. The Lens did not create or endorse the AKR
classification, evidence ladder, analyses or interpretations. See
[Lens attribution](docs/lens_attribution.md).

## Reuse

Start with [adapting the workflow](docs/adapting_the_workflow.md). Software is
MIT licensed. Synthetic examples are dedicated to the public domain under
CC0; no licence is granted here for third-party database exports.
