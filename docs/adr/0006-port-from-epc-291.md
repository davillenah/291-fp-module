# ADR 0006: modules are ported from EPC-291 once, then evolve here
**Decision.** The engines and norm data of `EPC-291` for this discipline are the starting point of the modules. Each is
copied once, split into `domain`, `parameters`, `presenter` and `record`, fed by `knowledge/standards` instead of
embedded tables, and given a manifest, templates in both languages and an example.
**Why.** The methods exist and were tested there; the structure of this harness is different (plugins, contract,
i18n, simulations), so a straight copy would not fit.
**Consequence.** Every ported module records its origin below. Nothing imports from `EPC-291`. PDFs, golden files and
project data are never copied. Norm values keep the status `pending review` until a person approves them.

## Origins
| Module | Source in EPC-291 (`harness/src/engines/` unless stated) | Ported |
|---|---|---|
| design basis (new, from the inputs of `calculation/fire_detection` and `disciplines/fire_protection/pipeline.py`) | `design-basis` | 2026-12-08 |
| spaces | `disciplines/fire_protection/spaces.py` | `spaces`, 2026-12-08 |
| detector selection, coverage, layout, zones, devices and quantities | `calculation/fire_detection` (coverage, layout, zoning), `disciplines/fire_protection/pipeline.py` (selection, schedules), `config/fire_protection/detector_selection.json` | `detector-layout`, 2026-12-08 |
| battery, notification circuits, loops | `calculation/fire_detection/power.py` | `loop-and-battery`, 2026-12-08 |
| audibility | `calculation/fire_detection/audibility.py` | `audibility`, 2026-12-08 |
| cause-and-effect | `disciplines/fire_protection/cause_effect.py` | `cause-and-effect`, 2026-12-08 |
| reference constants | `calculation/fire_detection/data/fire_detection_reference.json` | `knowledge/standards/{nfpa-72,bs-5839-1,fire-alarm-practice}`, 2026-12-08, every table `pending review` |
| research record | docs/governance/RESEARCH_FIRE_DETECTION.md (EPC-291) | `knowledge/research.json` (20 entries), 2026-12-08 |
| engineering procedure | docs/FIRE_DETECTION_ENGINEERING_PROCEDURE.md (EPC-291) | `docs/fire-detection-procedure.md` (gap analysis against EPC-291 left out), 2026-12-08 |

| facts, rules and studies of the discovery catalogues | `config/discovery/*` (fire entries only) | `docs/fire-facts.md`, 2026-12-08 |
| open items FDA-01 to FDA-21 | docs/BACKLOG.md (EPC-291) | `docs/agile/stories/fire-detection-open-items.md` and CHG-001 to CHG-009 |
| second fictitious installation (NFPA 72, industrial) | none: new for rule 19 | `examples/warehouse-nfpa72` |
| detector positions for plans | DXF fire layers of `config/dxf` stay with the drawing harness | `handoffs/drawing.json` |
| suppression review criteria | agent `senior-fire-protection-engineer` | `docs/specs/epics/EP-004-suppression.md` |

## What was adapted
- The engine functions (`epc_fire_detection`) became the pure `domain.py` of each module: every norm value arrives as
  an argument read from `knowledge/standards`, and the functions no longer validate types (the parameters do).
- The error type with Spanish and English texts became the harness errors; the wording moved to `words.<language>.json`
  and the templates.
- The building description and the interface list became the inputs of the modules `spaces` and `cause-and-effect`;
  the standard, the criteria and the evacuation strategy became the inputs of `design-basis`.
- A coverage value the research did not obtain (for example NFPA 72 heat detectors) is an open matter of the space
  instead of a stopped run; the project gives the coverage of the detector listing.
- `extra_attenuation_db` of the audibility study has no default any more.

## Not ported
- PDFs, golden files and project data (rule 22). The tests of EPC-291 were rewritten as tests of the modules, with the
  numbers of its engine for the same rooms as a regression check.
- The `fire_protection_lead` and `senior-fire-protection-engineer` agents: this harness has its own roster.
- The platform configuration of EPC-291 (the rest of the discovery catalogues, DXF layers, backlog views, platform
  schemas, the norm register records, the command line adapter): other harnesses own them or this harness has its own.
