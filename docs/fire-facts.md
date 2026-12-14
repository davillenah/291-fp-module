# Facts of a fire protection study

Ported once from the discovery catalogues of EPC-291 (facts, rules, studies, deliverables; see
`docs/adr/0006-port-from-epc-291.md`). Those catalogues belong to its platform and are not copied: only the fire facts
are kept, with the place where this harness takes each one. Every row is `pending review` until a person approves it.
A fact that cannot be derived is asked of the user (see `docs/questionnaire.md`), never invented.

## Facts
| Fact | Kind | Supplied by | Where it lives here |
|---|---|---|---|
| Floor area | scalar, m² | plan | `spaces.floor_area_m2` (published by `spaces`) |
| Ceiling heights and types | dataset | plan, measured | `spaces` inputs: `ceiling_height_m`, `ceiling_type` |
| Occupancy classification | choice | client | not yet an input (CHG-009) |
| Fire compartments | dataset | architect | not yet an input (CHG-009); needed before the escape routes |
| Applicable fire standard | reference | client, confirmed by a person | `design-basis` input `standard` |
| Fire authority having jurisdiction | text | client | not yet an input (CHG-009) |
| Fire detection required | choice | client | decided by the user before a project exists |
| Fire suppression required | choice | client | EP-004; today only signals (`suppression_signal` interfaces) |
| Fire detection zones | dataset, derived | this harness | `zones.schedule`, `zones.check` (published by `detector-layout`) |
| Release signal from detection | text, derived | this harness | interface of `cause-and-effect` with system `suppression_signal` |
| Release condition and suppression zones | text, dataset | suppression workstream | EP-004 |

## Rules of the process
- Fire detection is activated only when the client requires it; when it is excluded, only the behaviour of cables
  against fire and the fire stops at wall crossings remain, and they belong to other harnesses.
- A detection system needs a supply circuit and a signal path to its panel: the other harnesses are asked only for
  what the system itself requires, through the communication contract.
- Before designing detection, the standard, the authority, the occupancy, the compartments and the ceiling heights are
  required facts. A person must confirm the standard (gate: `fire standard confirmed`).

## Studies and documents
| Study | Question | Needs | Produces | Module here |
|---|---|---|---|---|
| Fire hazard assessment | Which hazards and which standard decide the detection concept? | standard, authority, occupancy, compartments | detection zones | none yet (CHG-009) |
| Fire detection layout | How many detectors and where? | ceiling heights, standard | detection zones | `detector-layout` |
| Battery and circuit calculation | Do the battery, circuits and notification meet the standard? | standard | none | `loop-and-battery`, `audibility` |
| Cause-and-effect matrix | What does each alarm trigger? | zones, interfaces | matrix, interface list | `cause-and-effect` |
| Fire detection device layout (drawing) | Where does each device go on the plans? | layout | drawing | drawing harness, through `handoffs/drawing.json` |
