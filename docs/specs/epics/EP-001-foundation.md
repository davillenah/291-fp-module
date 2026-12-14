# EP-001 Foundation
Harness: `291-fp-module` · Priority: 1 · Status: in progress

## Goal
Engine ready and the shared facts of every fire-protection study in one design basis, fed by standards data.

## Scope
- Engine and agents in place.
- One `design-basis` module and one fictitious example that runs the whole pipeline.
- Norm values read from `knowledge/standards`, never hard-coded.
- Engine tests on a real module.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [x] Skeleton copied from `291-lv-module` and renamed (done).
- [x] `design-basis` module: the facts every study shares, with a first fictitious example (`examples/office-building`).
- [~] Standards data in `knowledge/standards`, every value `pending review`: the values found by EPC-291 research are in (`nfpa-72`, `bs-5839-1`, `fire-alarm-practice`) but carry no file or page, because no primary standard was read. A person must read the standards and complete both (CHG-002).
- [x] Engine tests restored on the first module and its example.

## Source in EPC-291
norm records under `config/normative` of EPC-291, where the discipline has them. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
