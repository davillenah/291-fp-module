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
- First suppression memo PCI-MC-06, sprinkler hydraulics by the density/area method of NFPA 13 (2025), with its tables
  stored with file and page (EP-004, CHG-010). In the office example: 1,344 L/min at 4.27 bar, 2,294 L/min total for
  60 min (137.6 m3), supply margin 1.45 bar.
- Fire pump selection PCI-MC-07 by NFPA 20 (2025), fed by the sprinkler demand (CHG-011). Office example: 1,136 L/min
  rated, 5.79 bar minimum rated net pressure, shutoff 8.71 bar within the 12.1 bar rating.
- Portable extinguishers PCI-MC-08 by NFPA 10 (2026), CHG-012. Office example: one 3-A per floor (837 m2 each), the generator
  room with 20-B at 12 m.
- Clean agent PCI-MC-09 by NFPA 2001 (2025), CHG-013. Office example: server room 120.0 kg at 5.40 % (5.63 % at 30 C), electrical
  room 79.3 kg.
- Standpipe hydraulics PCI-MC-10 by NFPA 14 (2024), CHG-014; Hazen-Williams moved to `shared/hydraulics.py`. Office example:
  2,850 L/min at 8.32 bar with two standpipes.
- The owner's NFPA files were restyled (tables fitted to the page, 10.5 pt text, list marks joined to their text, bookmarks)
  and replace the old Word and PDF; the private library copies were refreshed and the pages cited by the 19 stored
  NFPA tables were updated to the new PDFs (table captions and clause headings searched, every one found).

## 2026-12-16
- Worldwide practice compared with the harness (two research agents): gaps logged as CHG-015 to CHG-024 with stories in
  `docs/agile/stories/worldwide-practice-gaps.md`; the ones with no standard in the library stay blocked.
- NFPA 22, 24 and 25 added to `knowledge/standards`; acceptance and listing tables for NFPA 13, 14, 20, 24, 2001 and 72;
  NFPA 20 pipe sizes and jockey pump. Every value `pending review`, with file, page and clause.
- Fire pump extended (CHG-011). Office example: 100 mm suction and discharge, jockey 3.8 L/min, stop 8.31 bar,
  start 7.63 bar, main pump start 6.95 bar (on the 140 % churn bound until a certified curve is declared).
- Water supply PCI-MC-11 (CHG-015). Office example: sprinklers govern with 137.6 m3, 151.4 m3 standard tank, 5.7 h
  filling at 400 L/min, private main 0.66 bar at 2,850 L/min.
- Acceptance tests PCI-MC-12 (CHG-017). Office example: working pressure 8.71 bar, 14.0 bar hydrostatic tests for 2 h,
  pump points 0 / 1,136 / 1,704 L/min, suction flushing 2,240 L/min.
- Maintenance plan PCI-MC-13 by NFPA 25 (CHG-016) and equipment specification PCI-ET-14 (CHG-023).
- `sprinklers.demand` also publishes the remote sprinkler flow and the K-factor; 220 tests pass.
