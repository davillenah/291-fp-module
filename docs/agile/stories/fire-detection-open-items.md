# Fire detection: open items of the port from EPC-291

One story per open item. Each `FDA-nn` is the identifier of the origin (EPC-291); the harness identifier is the `CHG`
of `docs/agile/PRODUCT_BACKLOG.md`. All of them keep norm values `pending review`.

## FDA-01 Lifecycle and design basis as structured inputs (CHG-009)
- Given a project with a fire strategy, a risk assessment and an authority,
- When the user fills the design basis,
- Then the strategy, the risk basis, the occupancy, the compartments and the authority are validated inputs published as `design.*`, and phase gates F0 to F9 are listed in `status`.

## FDA-04 Detector selection by hazard (CHG-003)
- Given the selection rule of `detector-layout/selection_rules.json`,
- When a space needs beam, multi-sensor, aspirating, linear heat, flame, gas or video detection,
- Then the rule names the technology with its source and review status, and the standards of CHG-002 give the values.

## FDA-06 Special spaces (CHG-003)
- Given a corridor, a sloped, peaked, high, beam or joist ceiling,
- When `detector-layout` lays it out,
- Then the positions follow the rules of the standard instead of an open matter, and the independent check `max_distance_to_detector` agrees.

## FDA-07 Device layouts on plans (CHG-006)
- Given `handoffs/drawing.json` and a project with real data,
- When `python harness.py handoff <project> --profile drawing` runs,
- Then the drawing harness receives positions, zones and spaces and draws them; this harness never draws.

## FDA-08 Manual call points (CHG-004)
- Given the escape routes and the travel distance and mounting height of the standard,
- When the placement runs,
- Then every point of the route is within the travel distance of a call point at the mounting height.

## FDA-09 Notification design (CHG-004)
- Given sounder, beacon and voice data of the manufacturer,
- When the notification is designed,
- Then coverage, strobe tables, speaker spacing and circuit splitting by the voltage budget are calculated.

## FDA-10 Loops and panels (CHG-004)
- Given the loop limits of the manufacturer,
- When loops and panels are designed,
- Then topology, isolators, devices per loop, spare capacity, networking and redundancy are checked.

## FDA-12 Zoning (CHG-004)
- Given the maximum area and the search distance of the standard,
- When the zones are planned,
- Then stair, shaft and void zones are included and the limits come from `knowledge/standards`, not from the project.

## FDA-13 Equipment catalogues (CHG-006)
- Given manufacturer data in the user's own nomenclature,
- When a catalogue is loaded,
- Then detectors, panels, call points, sounders, strobes, isolators and power supplies carry certification and currents as data.

## FDA-14 Documents (CHG-001)
- Given the six memos,
- When the design report, specification, data sheets, BOQ and RFQ are added,
- Then each is a module with templates in both languages reviewed by the user.

## FDA-15 and FDA-16 Commissioning, handover and maintenance (CHG-007)
- Given the interface list with an empty test record per line,
- When commissioning forms, the record of completion, the logbook and the periodic test plan are produced,
- Then every device, fault, cause-and-effect line, interface and sound level has its test form.

## FDA-17 Verification of the research values (CHG-002)
- Given the standards supplied as text in `library/`,
- When a person verifies each table of `knowledge/standards`,
- Then file, page and clause are recorded and the status changes only by that person's decision.

## FDA-18 Other technologies (CHG-003)
- Given the project types the user picks,
- When aspirating, beam, flame, linear heat, gas, video or hazardous-area devices are needed,
- Then each has its own module with an example that runs the whole pipeline.

## FDA-19 Interface with suppression (CHG-005)
- Given the suppression workstream (EP-004),
- When it starts,
- Then release, discharge status, flow and tamper switches and pre-alarm are defined as signals in `cause-and-effect` first.

## Not carried over
FDA-20 and FDA-21 (a platform for several disciplines and a shared document renderer) are solved by the structure of
this harness: one harness per discipline (ADR 0005) and the engine's own templates.
