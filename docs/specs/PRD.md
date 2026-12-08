# Product requirements

## Purpose
Fire protection engineering harness: produce fire-protection engineering calculation reports and data from validated project inputs, with traceable results.

## Users
A designer who owns the project data, and the licensed professional who reviews and signs.

## In scope
- Fire detection and alarm: spaces, detectors, loops, power.
- Cause-and-effect matrices and evacuation.
- Suppression (water, gas) as a later, separate workstream.
- Reports in Spanish or English, rebuilt from templates on every run, and numbered simulations with fictitious data.

## Out of scope
- Power supply design (`291-lv-module`).
- Communications of the alarm network (`291-elv-module`).
- Approval of engineering.

## Requirements
1. A change in an earlier module propagates through the whole pipeline.
2. Templates hold no project data and are never written by code.
3. Offline runs are reproducible.
4. Nothing private is published to the repository.
5. No norm value is hard-coded: it is read from `knowledge/standards` and stays `pending review` until a person approves it.

## Epics
| ID | Epic | PRD |
|---|---|---|
| EP-001 | Foundation | `docs/specs/epics/EP-001-foundation.md` |
| EP-002 | Detection and alarm | `docs/specs/epics/EP-002-detection-and-alarm.md` |
| EP-003 | Cause-and-effect and evacuation | `docs/specs/epics/EP-003-cause-and-effect-and-evacuation.md` |
| EP-004 | Suppression | `docs/specs/epics/EP-004-suppression.md` |
| EP-005 | Deliverables | `docs/specs/epics/EP-005-deliverables.md` |
| EP-006 | Contracts and integration | `docs/specs/epics/EP-006-contracts-and-integration.md` |
