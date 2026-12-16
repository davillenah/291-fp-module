# Sprint log

## 2026-12-07
- Harness created from the skeleton of `291-lv-module` (EP-001).
- Epics and their PRDs written from the structure of EPC-291.

## 2026-12-08
- Port of the fire detection work of EPC-291 (ADR 0006): six modules with templates in both languages, `examples/office-building`, input schemas, 79 new tests (164 in all, parity with the original engine checked on the same rooms), `knowledge/standards` tables (all `pending review`), 20 research entries, the engineering procedure.
- Second pass: `examples/warehouse-nfpa72`, `handoffs/drawing.json`, `docs/fire-facts.md`, stories of the open FDA items, suppression criteria in EP-004; a bug found by the new example (a word key shadowed by the tags map) was fixed with a test.
- Open items logged as CHG-001 to CHG-008; findings FND-001 to FND-003.
- NFPA 72 (2025) in the library: stored values checked with file, page and clause, four tables added (CHG-002).
  NFPA 10, 13, 14, 20, 22, 24, 25, 92, 101, 170 and 2001 copied to the private library for the suppression work.
