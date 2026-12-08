# EP-002 Detection and alarm
Harness: `291-fp-module` · Priority: 1 · Status: open

## Goal
Design the detection and alarm system of every space.

## Scope
- Spaces model.
- Detector selection and coverage.
- Loop design, cable and battery sizing.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [ ] `spaces` module.
- [ ] `detector-layout` module.
- [ ] `loop-and-battery` module.

## Source in EPC-291
calculation/fire_detection. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
