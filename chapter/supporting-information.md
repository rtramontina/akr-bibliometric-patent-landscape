# Working with the supporting information

[Chapter guide](README.md) · [Data access](../docs/code_and_data_availability.md)

Use the **Supporting Information** DOCX supplied separately with Chapter 1. The main manuscript, a PDF and the synthetic CSVs have different layouts. The extractor expects five Word tables and two embedded PNG figures in the original supporting document.

## Create local copies

Run the following command from the repository root with Python 3.11 or later. Replace the example path with the location of your authorized copy.

```bash
python3 scripts/extract_supporting.py "/path/to/Supporting Information.docx" \
  --out results/supporting
```

The [extractor](../scripts/extract_supporting.py) reads the Word package locally. It makes no network requests. Use a new output directory for every revision. An existing directory causes the command to stop before writing.

| Local files | Contents |
| --- | --- |
| `Table_S1.csv` through `Table_S5.csv` | UTF-8 text of the table cells in document order. Displayed percentages and symbols are preserved |
| `Figure_S1.png` and `Figure_S2.png` | Original image bytes linked to the supporting figure headings |
| `manifest.json` | SHA-256 hashes of the input and seven outputs, Python version and checks performed |

## What is checked

- The table count and headers must match the [chapter map](README.md#supporting-information).
- In Table S2, reviewed families plus families outside the review must equal the relevant families in each domain. The grade counts must sum to the reviewed count. The total row must match the sums across domains.
- In Table S5, the three complete periods must sum to the complete-year subtotal. Adding the partial year must give the full count for each theme.
- Each figure heading must point to one embedded PNG. The extractor follows the Word document relationships and does not infer figure numbers from internal image filenames.

The checks cover structure and count reconciliation. Percentages, biological interpretations and patent classifications require independent review. The PNGs preserve the figures as supplied. Rebuilding the underlying network would also require the original term and edge tables.

Keep the output in the ignored `results/` directory. Tables S3 and S4 include individual record identifiers. Follow the [data governance guidance](../docs/data_governance.md) before sharing any material.
