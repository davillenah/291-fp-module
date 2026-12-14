# Design handover

This harness resolves the fire detection and alarm design. Diagrams, plans, 3D and BIM models, and any CAD tool or MCP server belong
to an independent harness (`modeler3d-harness`), which receives one envelope of the communication contract.

```
python harness.py run ../00-projects/<project>/<language>/fire-protection
python harness.py handoff ../00-projects/<project>/<language>/fire-protection --profile <profile>
```

The result is `.fireprotectionharness/build/handoff/<profile>.json` inside the project. The requested names are listed in
`handoffs/<profile>.json`; asking for something nobody publishes is an error.

## Profiles
| Profile | Consumer | Outputs |
|---|---|---|
| `drawing` | drawing harness | `spaces.list`, `detectors.schedule`, `detectors.totals`, `zones.schedule` |

The file is refused for a project with invented data (every example). The symbols and the layers of the plans belong to
the drawing harness.

## Limits
The file holds project data: it stays with the project and is never committed.
