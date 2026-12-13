# Search record and limitations

[Chapter guide](../chapter/README.md) · [Data access](../docs/code_and_data_availability.md)

The two analyses use the July 2026 snapshots described in Supporting Table S1. The search parameters below document the archived work. A new query can return different results as databases change.

| Source | Search history | Unit used in the chapter |
| --- | --- | --- |
| Web of Science Core Collection | The archived records span 1974 through July 2026. The original query, exact execution date and complete filter settings could not be recovered | One indexed publication. Themes can overlap across title, abstract, author keywords, Keywords Plus, Web of Science categories and research areas |
| [The Lens](https://www.lens.org/) | The unquoted search `aldo keto reductase` was checked on 2026-07-22 against the earlier publication export. The sets of publication identifiers matched | One source-defined simple family for the application landscape. Each selected family has one primary domain |

## Interpreting the snapshot

Complete-year comparisons end in 2025. The 2026 interval covers January through July. Keep this interval separate when calculating growth. Do not combine the chapter’s Web of Science counts with separate Scopus searches, application-specific subsets or citation counts from other platforms.

The [Lens search settings](lens_2026-07-22.json) describe the reconciled API request. Quotation marks and field restrictions change its scope. The matched identifier sets establish which publications were included. Relevance to AKRs required a separate title and abstract review followed by a targeted assessment of selected families.

## Planning a new search

The [scholarly template](scholarly_query_template.txt) and [patent template](patent_query_template.json) are starting points for prospective searches. They contain placeholders. Using them cannot recover the missing Web of Science settings or reproduce the historical Lens query.

For each run, save the exact syntax, platform, filters, document types, execution date, hit count, export filename and checksum in a local copy of the [search log](search_log_template.csv). Keep each database and search stratum separate. Consult [The Lens attribution note](../docs/lens_attribution.md) for patent data.
