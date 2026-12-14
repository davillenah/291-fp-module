# EP-002 Detection and alarm
Harness: `291-fp-module` · Priority: 1 · Status: in progress

## Goal
Design the detection and alarm system of every space.

## Scope
- Spaces model.
- Detector selection and coverage.
- Loop design, cable and battery sizing.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] `spaces` module.
- [x] `detector-layout` module (selection, coverage, grid, zones, device schedule, quantities).
- [x] `loop-and-battery` module (battery, notification circuits, loops).
- [ ] Special spaces (corridors, sloped, beam, high ceilings), manual call points, loop and panel design (CHG-003, CHG-004).

## Source in EPC-291
calculation/fire_detection. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
