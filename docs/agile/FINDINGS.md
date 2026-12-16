# Findings

Internal technical findings. External facts with sources go to `knowledge/research.json` instead.

## FND-001 (2026-12-08): a coverage value the research did not obtain stopped the whole run in EPC-291
`coverage_rule` refused NFPA 72 heat detectors (no value obtained) and the pipeline stage was blocked. Here the space
becomes an open matter of `detector-layout` (`no_coverage`) and the project gives the coverage of the detector
listing in `spaces.<space>.coverage`. No value of another standard is borrowed (rule 19). Paths: `modules/detector_layout/domain.py`.

## FND-002 (2026-12-08): the notification voltage allowance is derived, not defaulted
EPC-291 derived the percentage limit of the circuits from the panel and appliance voltages of the project. The design basis
publishes both (`design.criteria.notification`), including `allowable_drop_pct`, so that no study repeats the derivation.

## FND-003 (2026-12-08): device tags and space identifiers share a letter
A smoke detector is `<floor>-S<nnn>` and a space is `S<nn>`: the tags are unique but easy to misread. Kept as in EPC-291; decide the project nomenclature with the user before the drawings (CHG-006).

## FND-004 (2026-12-16): the page text of NFPA summary tables misaligns columns
`pdftotext -layout` moves frequencies and clauses of multi-line cells of NFPA 25 Tables 5.1.1.2 to 13.1.1.2 to the
wrong row, and shifts the metric column of NFPA 24 Table 10.10.2.1.3. The rows stored in `nfpa25-itm` come from a table
extraction (PyMuPDF), with the sprinkler rows checked against the page image; the NFPA 24 metric flows were matched to
the US customary column of the same row. Read future tables the same way.

## FND-005 (2026-12-16): an output family belongs to one module
`water.*` is owned by `sprinkler-hydraulics` (`test_module_ownership`), so the water supply memo publishes
`supply.reserve`. A new memo picks a family of its own name.
