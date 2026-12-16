# Product backlog

Macro backlog: one line per epic. Each epic has its PRD with the stories; the stories enter the sprint backlog only when
the epic is started. `CHG` is a change left open by an earlier modification. Priority: 1 highest. Status: open,
in progress, blocked, done. No project data here.

Scope: fire protection engineering harness. One discipline is finished before the next starts.

## Epics
| ID | Epic | Goal | PRD | Priority | Status |
|---|---|---|---|---|---|
| EP-001 | Foundation | Engine ready and the shared facts of every fire-protection study in one design basis, fed by standards data. | `docs/specs/epics/EP-001-foundation.md` | 1 | in progress |
| EP-002 | Detection and alarm | Design the detection and alarm system of every space. | `docs/specs/epics/EP-002-detection-and-alarm.md` | 1 | in progress |
| EP-003 | Cause-and-effect and evacuation | Define what each alarm triggers and how people leave. | `docs/specs/epics/EP-003-cause-and-effect-and-evacuation.md` | 2 | in progress |
| EP-004 | Suppression | Size water and gas suppression systems (later workstream). | `docs/specs/epics/EP-004-suppression.md` | 2 | in progress |
| EP-005 | Deliverables | Issue the documents of the discipline in Spanish and English, rebuilt from templates on every run. | `docs/specs/epics/EP-005-deliverables.md` | 3 | open |
| EP-006 | Contracts and integration | Exchange data with the other harnesses only through the versioned communication contract. | `docs/specs/epics/EP-006-contracts-and-integration.md` | 2 | open |

## Changes left open (CHG)
Stories with Given / When / Then: `docs/agile/stories/fire-detection-open-items.md`. Origin: the port of the fire detection work of EPC-291 (`docs/adr/0006-port-from-epc-291.md`, 2026-12-08). The `FDA-nn` items are the ones of that repository, kept only to trace the origin.

| ID | Change | Impact | Affected paths | Priority | Status |
|---|---|---|---|---|---|
| CHG-001 | The six ported modules (`design-basis`, `spaces`, `detector-layout`, `loop-and-battery`, `audibility`, `cause-and-effect`) have an English and a Spanish template written for the port, not by the user. A person must review the wording. | Documents of the modules carry unreviewed wording. | `src/fireprotectionharness/modules/*/template.*.md`, `words.*.json` | 1 | open |
| CHG-002 | Every value in `knowledge/standards/{nfpa-72,bs-5839-1,fire-alarm-practice}` comes from secondary pages (FDA-05, FDA-17): no clause, file or page. Read the standards from `library/`, complete each table with its page and approve the values. | Nothing is verified; results are preliminary. | `knowledge/standards/`, `knowledge/research.json` | 1 | partly done 2026-12-16: NFPA 72 (2025) is in the library; the three NFPA 72 tables were checked against it (file, page and clause; the 60 h of older editions removed) and four tables added: heat detector reduction with ceiling height, wall and ceiling visual appliances, sleeping area visual. Still secondary: BS 5839-1 and fire-alarm-practice (not in the library). Every value stays pending review by a licensed professional |
| CHG-003 | Layout of special spaces: corridors, sloped, peaked, high, beam and joist ceilings, voids, air flow (FDA-06); other technologies (FDA-18). Today these spaces are an open matter. | Spaces `sloped`, `beamed`, `coffered`, hazardous, high air flow and corrosive are not designed. | `modules/detector_layout`, `modules/detector_layout/selection_rules.json` | 2 | open |
| CHG-004 | Manual call point placement along the escape routes (FDA-08), notification design with strobes and voice (FDA-09), loop and panel design with isolators and networking (FDA-10), zoning plan with search distance (FDA-12). | The reference values of manual call points are stored but no module uses them. | `modules/` (new), `knowledge/standards/bs-5839-1` | 2 | open |
| CHG-005 | `evacuation` module (escape routes, signage) and the evacuation sequence by zone that a phased or staged strategy needs (FDA-19 for the suppression signals). | A phased or staged evacuation is an open matter of `cause-and-effect`. | `modules/cause_and_effect`, `modules/` (new) | 2 | open |
| CHG-006 | Device layouts on plans and the symbols (FDA-07): through the communication contract to the drawing harness, never by drawing here. Equipment catalogues (FDA-13) as data. | The positions are published (`detectors.schedule`) but no drawing consumes them. | `handoffs/`, `docs/communication-contract.md` | 3 | open |
| CHG-007 | Commissioning and acceptance forms, handover and maintenance plans (FDA-15, FDA-16). The interface list already carries an empty test record per line. | No commissioning document yet. | `docs/specs/epics/EP-005-deliverables.md` | 3 | open |
| CHG-009 | Facts that EPC-291 asks before designing detection and that are not inputs here yet: occupancy classification, fire compartments, fire authority, fire hazard assessment study (FDA-01; `docs/fire-facts.md`). | The design basis does not record the authority or the compartments. | `modules/design_basis`, `docs/fire-facts.md` | 2 | open |
| CHG-008 | A golden report set built from `examples/office-building` (goldens are private and not versioned, see `docs/testing.md`): create `projects/reference-project` from the example and run `python -m tests.golden.update` on purpose. | The golden tests are skipped without it. | `tests/golden/`, `tests/support.py` | 3 | open |
| CHG-010 | Sprinkler hydraulics PCI-MC-06 (EP-004): density/area method of NFPA 13 (2025) along one declared critical path, sprinklers upstream discharging at the pressure of their node, hose allowance and duration, supply curve from a flow test. Not covered: gridded and looped systems (no network balancing), branch lines calculated on their own, room design and special design areas, storage, fire pump sizing (NFPA 20) and tank (NFPA 22), fittings equivalent lengths from Table 28.2.3.1.1 (declared by the designer). | A looped or gridded system is not calculated. | `modules/sprinkler_hydraulics`, `knowledge/standards/nfpa-13` | 2 | open |
| CHG-011 | Fire pump selection PCI-MC-07 (EP-004): smallest standard capacity of NFPA 20 Table 4.10.2 covering the demand at up to 150 %, minimum rated net pressure from the guaranteed 65 % head at 150 % flow (straight line between), shutoff at 140 % plus the highest suction against the component rating. Not covered: suction pipe sizing (4.16), driver and controller, jockey pump, tank sizing by NFPA 22, acceptance test. | A designer may prefer a pump rated at or above the demand; today the smallest admissible one is adopted. | `modules/fire_pump`, `knowledge/standards/nfpa-20` | 2 | open |
