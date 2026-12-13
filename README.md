# Aldo–keto reductases · Research and innovation landscape

Companion to Robson Tramontina’s landscape chapter in *The Enzymes*, **Mapping the Aldo-Keto Reductase Research and Innovation Landscape**.

[Chapter guide](chapter/README.md) · [Supporting information (PDF)](chapter/supporting-information/Supporting_information.pdf) · [Tables S1–S5 (CSV)](chapter/supporting-information.md) · [Data access](docs/code_and_data_availability.md) · [Software citation](CITATION.cff)

The chapter follows two lines of evidence. Publications describe which questions researchers study. Patent families group related filings so that an invention filed in several jurisdictions can be counted once. The two analyses use different denominators.

| I want to… | Start here |
| --- | --- |
| Trace a figure or table to its source | [Guide to the chapter and its supplement](chapter/README.md) |
| Check the search methods | [Search record and limitations](queries/README.md) |
| Download the tables | [S1](chapter/supporting-information/Table_S1.csv) · [S2](chapter/supporting-information/Table_S2.csv) · [S3](chapter/supporting-information/Table_S3.csv) · [S4](chapter/supporting-information/Table_S4.csv) · [S5](chapter/supporting-information/Table_S5.csv) |
| Check a local Word copy of the supplement | [Extraction and checks](chapter/supporting-information.md#optional-local-extraction) |
| Run a small example without database access | [Quick start](#quick-start) |
| Adapt the workflow to another enzyme family | [Methods guide](docs/adapting_the_workflow.md) and [input schema](schemas/data_dictionary.csv) |

## Quick start

Use Python 3.11 or later from the repository root. The example uses only the standard library, runs offline and requires no credentials.

```bash
python3 scripts/run_synthetic_workflow.py \
  --scholarly examples/synthetic/scholarly_records.csv \
  --patents examples/synthetic/patent_records.csv \
  --out results/synthetic
python3 -m unittest discover -s tests -v
```

The [fictional inputs](examples/synthetic/) contain six articles and six patent publications. One duplicate article is removed and two filings share a family. The result is **five unique articles and five patent families**. The tests compare all seven outputs with the [expected files](examples/expected/).

## What the example computes

| Output | Unit or rule |
| --- | --- |
| [Annual counts](examples/expected/scholarly_annual.csv) and [article domains](examples/expected/scholarly_domain.csv) | One retained article per row of the input after deduplication |
| [Exclusions](examples/expected/scholarly_exclusions.csv) | Source ID, zero-based index of the retained row and matching rule |
| [Keyword edges](examples/expected/keyword_edges.csv) | Each distinct keyword pair contributes at most once per article |
| [Family representatives](examples/expected/patent_families.csv) and [patent domains](examples/expected/patent_domain.csv) | One representative per supplied simple family ID |
| [Manifest](examples/expected/manifest.json) | Counts before and after grouping |

The example reads one preassigned domain per record. The chapter allows a publication to match several research themes. Relevance screening, evidence grading, database retrieval and Zotero reconciliation require separate review. The example alone cannot recreate the chapter figures.

## Reuse

- [Running and testing](docs/running.md) covers the Python commands, optional Snakemake workflow and R plotting template.
- [Analysis code](src/enzyme_landscape/) implements the counting rules. The [evidence scale](schemas/evidence_taxonomy.csv) defines the supplied patent grades.
- [Reproducibility checklist](docs/reproducibility_checklist.md), [responsible use](docs/responsible_use.md) and [Zotero workflow](docs/zotero_workflow.md) cover decisions outside the example.

The [MIT license](LICENSE) covers the software. The synthetic inputs are available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). These licenses do not extend to the chapter’s supporting information or third-party database records. Licensed exports, the manuscript and private Zotero records stay outside Git. See [data governance](docs/data_governance.md) and [The Lens attribution](docs/lens_attribution.md).
