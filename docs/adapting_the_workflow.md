# Adapting the workflow

The workflow was developed for AKRs but can support other enzyme families and
biotechnology domains. Adaptation requires a new, versioned evidence model;
changing labels alone is not sufficient.

## Elements to replace

1. **Enzyme-family terminology:** canonical name, orthographic variants and
   legacy function names. Do not use a short acronym wildcard alone.
2. **Seed publications:** verified nomenclature, structural and primary
   biochemical records that define inclusion and known false positives.
3. **Identifiers:** accepted gene/protein symbols, accessions and family/domain
   evidence. A database annotation or sequence similarity is not catalytic
   proof.
4. **Application taxonomy:** define overlapping scholarly themes separately
   from any exclusive patent primary-domain classification.
5. **Patent queries:** include canonical terms, verified legacy terms and gene
   symbols, then validate broad reductase terminology independently.
6. **Bibliometric databases:** record exact platform, query, date, filters,
   result count and export filename. Analyse each database independently before
   any merge.
7. **Clustering parameters:** record counting method, thresholds, resolution,
   layout seed and sensitivity analyses. Clusters are literature structures,
   not enzyme classes.
8. **Validation samples:** predefine random and high-impact strata and keep the
   reviewed passages supporting higher evidence levels.
9. **Figure labels:** state denominator, counting method and partial-year or
   incomplete-priority caveats in each caption.
10. **Zotero collections:** create separate project, scholarly and patent
    collections; preserve cited-only exports and item-key audit tables.

## Generic sequence

1. Define the research question and evidential boundaries.
2. Develop terminology and verified seed records.
3. Retrieve scholarly publications with a logged query.
4. Validate, standardise and deduplicate without overwriting raw exports.
5. Construct bibliometric networks with threshold sensitivity.
6. Identify and manually interpret thematic clusters.
7. Retrieve patent documents under authorised access.
8. Normalise publications to documented patent-family identifiers.
9. Classify relevance and disclosed evidence with manual review gates.
10. Compare scholarly and technological trajectories using separate
    denominators and compatible time units.
11. Validate influential publications and landmark patent families.
12. Generate versioned tables, figures, manifests and cited-only references.

## Minimum direct-verification gates

- Do not classify a generic aldehyde, carbonyl or ketone reductase as the
  target family without accepted nomenclature, sequence/domain, structure or
  primary evidence.
- Keep purified-enzyme activity, cellular phenotype, pathway performance and
  process evidence separate.
- Treat patents as technical/legal documents, not independent replication.
- Use `VERIFY:` for unresolved scientific metadata and `TBC:` for editorial
  fields rather than inventing values.

