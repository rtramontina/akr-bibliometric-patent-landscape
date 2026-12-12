# Running and testing the workflow

[Home](../README.md) · [Input fields](../schemas/data_dictionary.csv) · [Example outputs](../examples/expected/)

## Python example

Use Python 3.11 or later in the repository root. The core example and all unit tests use the standard library. Neither an installation step nor database credentials are required.

```bash
python3 scripts/run_synthetic_workflow.py \
  --scholarly examples/synthetic/scholarly_records.csv \
  --patents examples/synthetic/patent_records.csv \
  --out results/synthetic
python3 -m unittest discover -s tests -v
```

The tests run the example in a temporary directory and compare the six CSVs and JSON manifest byte for byte with the expected outputs. Keep any new inputs outside the tracked example folders. Choose a new output path to preserve earlier runs.

## Counting rules

- **Articles.** Each CSV needs `source_id`, `title` and a four-digit `year`. The CLI uses the normalized DOI when present and the source ID otherwise. A record with a repeated source ID and inconsistent DOI metadata stops the run for review. Matching titles with distinct IDs are not automatically merged by the CLI. Inspect title and year manually for residual duplicates.
- **Terms.** Separate keywords with semicolons. Within one article, repeated terms contribute once. Each unordered pair gets a weight of one for that article. The example applies no frequency threshold.
- **Patents.** Supply one row per publication with a simple family ID, an ISO priority date and a reviewed [evidence grade](../schemas/evidence_taxonomy.csv). The representative has the earliest priority date, with publication number breaking ties. A conflicting family domain or grade stops the run.
- **Domains.** The example expects one label per row. Missing values are counted as `UNCLASSIFIED`. The chapter’s overlapping scholarly themes require a separate assignment table.

The example checks DOI syntax only. It cannot determine enzyme identity, screen a patent or assign a grade from the text. Record any manual review separately using the [checklist](reproducibility_checklist.md).

## Optional Snakemake runner

For the same seven outputs, install the [pinned runner](../workflow/requirements.txt) in a separate environment. Run these commands on macOS or Linux from the repository root.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r workflow/requirements.txt
.venv/bin/snakemake --snakefile workflow/Snakefile --cores 1
```

The [Snakefile](../workflow/Snakefile) uses [two input paths](../workflow/config.example.yaml). It tracks all seven outputs under `results/synthetic/` and the Python source files. Removing one output schedules the full example again.

## Optional plotting

The [R template](../figures/generate_figures.R) uses ggplot2 and the columns `year` and `count`. After the example run, the following command produces an illustrative bar chart.

```bash
Rscript figures/generate_figures.R results/synthetic/scholarly_annual.csv results/synthetic/annual.pdf
```

The [Conda environment](../environment.yml) includes R and ggplot2. The [optional analysis dependencies](../requirements-lock.txt) support further exploration. The original chapter artwork is supplied separately.
