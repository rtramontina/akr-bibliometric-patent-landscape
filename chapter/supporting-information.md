# Supporting information for the landscape chapter

[Chapter guide](README.md) · [Data access](../docs/code_and_data_availability.md)

Read the [supporting information (PDF)](supporting-information/Supporting_information.pdf) for *Mapping the Aldo-Keto Reductase Research and Innovation Landscape*. The five tables below are also available individually in UTF-8 CSV format.

| Download | Contents |
| --- | --- |
| [Table S1](supporting-information/Table_S1.csv) | Datasets, counting units and scope |
| [Table S2](supporting-information/Table_S2.csv) | Patent review coverage and evidence grades by domain |
| [Table S3](supporting-information/Table_S3.csv) | Disagreements about the role of an AKR in a patent family |
| [Table S4](supporting-information/Table_S4.csv) | Two families with the same representative publication |
| [Table S5](supporting-information/Table_S5.csv) | Thematic counts for complete years and the partial 2026 snapshot |

The chapter draws on the Web of Science Core Collection and [The Lens](../docs/lens_attribution.md). The identifiers beginning with `LENS-AKR-V03-` in Tables S3 and S4 are project identifiers. The [search record](../queries/README.md) explains the scope of each snapshot.

## Optional local extraction

If you have an authorized Word copy of the supporting information, you can extract and check its tables locally using Python 3.11 or later. Run the following command from the repository root with the path to your DOCX. The public PDF and CSV files can be read directly.

```bash
python3 scripts/extract_supporting.py "/path/to/Supporting Information.docx" \
  --out results/supporting
```

The [extractor](../scripts/extract_supporting.py) reads the Word package locally. It makes no network requests. Use a new output directory for every revision. An existing directory causes the command to stop before writing.

| Local files | Contents |
| --- | --- |
| `Table_S1.csv` through `Table_S5.csv` | UTF-8 text of the table cells in document order. Displayed percentages and symbols are preserved |
| `manifest.json` | SHA-256 hashes of the input and extracted files, Python version and checks performed |

## What is checked

- The table count and headers must match the [chapter map](README.md#supporting-information).
- In Table S2, reviewed families plus families outside the review must equal the relevant families in each domain. The grade counts must sum to the reviewed count. The total row must match the sums across domains.
- In Table S5, the three complete periods must sum to the complete-year subtotal. Adding the partial year must give the full count for each theme.
- The current supplement contains five tables. For older Word copies with two supporting figures, the extractor also checks the image relationships and saves both embedded PNG files. It rejects incomplete figure pairs.

The checks cover structure and count reconciliation. Percentages, biological interpretations and patent classifications require independent review. Rebuilding the chapter’s keyword network would also require the original term and edge tables.

Keep local extractions in the ignored `results/` directory. See the [data governance guidance](../docs/data_governance.md) before sharing additional material.
