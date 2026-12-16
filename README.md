# 291-fp-module

Fire protection engineering harness. Self-contained calculation modules, project data kept apart, and a versioned contract to talk to the
harnesses of other disciplines.

## Quick start
No installation needed:
```
python harness.py modules
python harness.py run ../00-projects/<project>/<language>/fire-protection
python harness.py validate ../00-projects/<project>/<language>/fire-protection/build/exchange.json
python harness.py knowledge search "<terms>"
python -m unittest discover -s tests -t .
```
Requires Python 3.11+, numpy and matplotlib. `pip install -e .` also provides the `fireprotectionharness` command.

## Layout
| Path | Content |
|---|---|
| `src/fireprotectionharness/core` | Engine: registry, pipeline, parameters, templating |
| `src/fireprotectionharness/contracts` | Communication contract |
| `src/fireprotectionharness/modules` | One self-contained plugin per memo |
| `src/fireprotectionharness/shared` | Domain knowledge used by several modules |
| `src/fireprotectionharness/knowledge` | Research repository |
| `../00-projects/` | Data of each job, outside the harness; `build/` is generated |
| `knowledge/research.json` | Research already done |
| `.claude/agents/` | Engineering and platform agents |
| `tests/` | Unit, integration, golden and agent tests |
| `docs/` | Documentation |

## Documentation
[Architecture](docs/architecture.md) · [Coding standards](docs/coding-standards.md) · [Testing](docs/testing.md) ·
[Communication contract](docs/communication-contract.md) · [Agents](docs/agents.md) ·
[Adding a module](docs/adding-a-module.md) · [Project setup](docs/project-setup.md) · [Product requirements](docs/specs/PRD.md) ·
[Backlog](docs/agile/PRODUCT_BACKLOG.md) · [Decisions](docs/adr)

## Status
Phase E1: the engine is in place and six modules were ported from EPC-291 (`design-basis`, `spaces`, `detector-layout`, `loop-and-battery`, `audibility`, `cause-and-effect`), with the example `examples/office-building`. Suppression (EP-004) adds five memos built from the NFPA standards of the private library: `sprinkler-hydraulics` (NFPA 13), `fire-pump` (NFPA 20), `extinguishers` (NFPA 10), `clean-agent` (NFPA 2001) and `standpipe` (NFPA 14), followed by `water-supply` (NFPA 13, 14, 22, 24), `acceptance-tests` (NFPA 13, 14, 20, 24, 2001, 72), `itm-plan` (NFPA 25) and the equipment `technical-specification`. Every norm value is `pending review`. The macro plan is
`docs/agile/PRODUCT_BACKLOG.md`; each epic has its PRD in `docs/specs/epics/`. Results will be preliminary until a
licensed professional reviews and signs them.

## Scope
Fire protection engineering harness. See `docs/specs/PRD.md`. Other disciplines are independent harnesses; data crosses only through the
communication contract.

## What is not in this repository
Project inputs, images, published reports, golden reports built from private data, standards documents and
simulations are private (see `.gitignore`).
