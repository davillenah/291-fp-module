# EP-003 Cause-and-effect and evacuation
Harness: `291-fp-module` · Priority: 2 · Status: open

## Goal
Define what each alarm triggers and how people leave.

## Scope
- Cause-and-effect matrix.
- Evacuation routes and signage.

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [ ] `cause-effect` module.
- [ ] `evacuation` module.

## Source in EPC-291
disciplines/fire_protection/cause_effect.py. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
