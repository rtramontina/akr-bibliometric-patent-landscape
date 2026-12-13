# Reader’s guide to the landscape chapter

[Repository home](../README.md) · [Search record](../queries/README.md) · [Supporting information (PDF)](supporting-information/Supporting_information.pdf) · [Download tables](supporting-information.md)

*Mapping the Aldo-Keto Reductase Research and Innovation Landscape* connects the reactions of individual AKRs with research trends and patent disclosures. Use the following map to identify which evidence supports each part of the argument.

## Main figures and tables

| Chapter item | What to look for | Evidence to consult |
| --- | --- | --- |
| Figure 1 | Selection of a carbonyl group and a cofactor | The biochemical studies cited in the legend and Table 1 |
| Figure 2 | Change in annual publication counts | The archived Web of Science series. Table S1 gives the counting unit and S5 separates the partial year |
| Figure 3 | Changes in the share of publications on each topic | Table S5. A paper can match several themes, so percentages across themes need not add to 100% |
| Figure 4 | Keyword co-occurrence and median publication year | The network links terms used in the same publications. The median year describes when a term appeared in the archive |
| Figure 5 | How substrate position, reaction chemistry and cellular context affect AKR function | The primary studies in the legend, Table 1 and the discussion of NphT in Section 8 |
| Figure 6 | Patent screening, application domains and earliest priority years | Tables S1, S2 and S4. The priority-year subsets overlap, whereas each family has one primary domain |
| Table 1 | Substrate, cofactor and measured product | The cited enzyme studies and their assay conditions |
| Table 2 | What each patent reports about the intended use | The [patent publications](#patent-publications) and the specific examples cited in the chapter |
| Table 3 | Questions that remain open | The starting evidence and proposed measurements occupy separate columns |

## Supporting information

The [supporting information](supporting-information/Supporting_information.pdf) explains the five tables below. Each table links to a CSV file.

| Item | Question it answers | How to interpret it |
| --- | --- | --- |
| [Table S1](supporting-information/Table_S1.csv) | Which datasets and counting units were used? | Distinguish publications, theme assignments, patent filings and simple families |
| [Table S2](supporting-information/Table_S2.csv) | Which patent domains received detailed review? | The grade counts describe only the 30 families selected for review |
| [Table S3](supporting-information/Table_S3.csv) | Where did classifications differ? | The disagreements concern the role of an AKR within an invention |
| [Table S4](supporting-information/Table_S4.csv) | Can two families share a representative publication? | The sensitivity check uses the publication as an alternative counting unit |
| [Table S5](supporting-information/Table_S5.csv) | How do the three complete periods relate to the full snapshot? | For each theme, add the partial year once after summing the three periods |

## Patent publications

These links open individual public documents. For each example, check the substrate, product and measurement basis before comparing values across sources.

| Subject | Publication | Locator |
| --- | --- | --- |
| AKR1C3 and prodrug sensitivity | [WO 2010/044686 A1](https://patents.google.com/patent/WO2010044686A1/en) | Patient selection and drug activation |
| YtbE and cofactor recycling | [WO 2012/142921 A1](https://patents.google.com/patent/WO2012142921A1/en) | [Example 24 in the original scan](https://patentimages.storage.googleapis.com/40/47/3a/9762dbc8f96d7b/WO2012142921A1.pdf#page=14) |
| KmAKR M13 | [CN 113621589 A](https://patents.google.com/patent/CN113621589A/en#p0110) | Example 11, Figure 6 |
| KdAKR M6 | [CN 116103255 A](https://patents.google.com/patent/CN116103255A/en#p0127) | Example 14, Figure 7 |
| ZMO0976 and xylose metabolism | [WO 2012/106394 A2](https://patents.google.com/patent/WO2012106394A2/en) | Experimental discussion of furfural and xylose reduction |
| Lignified plant material | [WO 2013/126230 A1](https://patents.google.com/patent/WO2013126230A1/en) | Enzyme combinations in claims 1, 15 and 16 |

A patent publication and a related article may describe the same experiments. For example, compare the M6 disclosure with [Dai et al.](https://pubmed.ncbi.nlm.nih.gov/37641876/) before interpreting the reported space–time yields. The [evidence scale](../schemas/evidence_taxonomy.csv) records what the disclosure contains. Commercial adoption requires separate evidence.
