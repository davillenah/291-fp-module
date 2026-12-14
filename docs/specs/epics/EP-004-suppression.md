# EP-004 Suppression
Harness: `291-fp-module` · Priority: 2 · Status: open

## Goal
Size water and gas suppression systems (later workstream).

## Scope
- Water-based systems.
- Gaseous agent systems.
- Review criteria carried over from the suppression reviewer of EPC-291 (leads, no norm value): occupancy hazard class and its discharge density and design area; water reserve and autonomy; flow and pressure at the design point from a hydraulic calculation; main and jockey pump with curve test and emergency power; sprinkler spacing, obstructions and area per sprinkler; consistency between the hydraulic calculation, the pump, the sprinkler layout and detection. Standards named there, to read before any value: NFPA 13, 14, 20, 24, 10 and IRAM 3597 (hydrants).

## Out of scope
What belongs to another harness: it is reached only through the communication contract (rule 9).

## Stories
- [ ] Research of the discipline.
- [ ] `water-suppression` module.
- [ ] `gas-suppression` module.

## Source in EPC-291
the agent `senior-fire-protection-engineer` (criteria only, see Scope); no engine exists there for suppression. Ported once, as in `docs/adr/0006-port-from-epc-291.md`.

## Acceptance
- Every story is done with tests; both languages are generated; no design value is hard-coded.
- Norm values are read from `knowledge/standards` and stay `pending review` until a person approves them.
- The example in `examples/` runs the whole pipeline for what this epic covers (rule 19).
