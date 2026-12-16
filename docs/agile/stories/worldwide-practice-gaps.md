# Gaps against worldwide practice

Origin: 2026-12-16 comparison of the harness with the workflow that NFPA, EN, ISO and FM Global expect of a
fire-protection design. The research came from secondary sources: every clause and value is verified against the
standard in `library/` before it is used, and stays `pending review` until a licensed professional approves it.

## CHG-015 Water supply
- Given a sprinkler and hose demand and a hazard classification, when the water supply is designed, then the
  reserve duration and volume come from NFPA 13 with clause and page, the tank is sized by NFPA 22, and the yard main
  is sized by NFPA 24 with Hazen-Williams from `shared/hydraulics.py`.
- Given a supply curve that does not cover the demand, when the module runs, then it reports the deficit and does not
  pick a tank or pump by itself.

## CHG-016 Inspection, testing and maintenance
- Given the systems of a project, when the maintenance plan is issued, then each component has the inspection, test
  and maintenance frequencies of NFPA 25 (2026), with clause and page.

## CHG-017 Acceptance tests
- Given a designed system, when the commissioning forms are issued, then each test states its pass criterion from the
  standard (hydrostatic pressure and duration, pump acceptance points, enclosure integrity, alarm and
  cause-and-effect) and an empty record.

## CHG-018 Design basis and fire risk assessment
- Given the hazard areas of a project, when the design basis is issued, then each area records its combustible load,
  compartment and exposure, the system chosen or the reason for none, and the standard set that applies.
- Blocked until NFPA 850 and FM Global DS 1-20 are in the library.

## CHG-019 Battery energy storage
- Given a BESS with its UL 9540A report, when it is designed, then separations, rated rooms, sprinkler density,
  detection and the emergency response plan follow NFPA 855 and FM Global DS 5-33, with clause and page.
- Blocked until NFPA 855 and FM Global DS 5-33 are in the library.

## CHG-020 Photovoltaic plants
- Given a PV plant, when it is designed, then inverter and transformer stations, substation and control building
  are protected by NFPA 850 and the FM Global data sheet for PV, and an example in `examples/` runs the whole pipeline.
- Blocked until the standards are identified and in the library.

## CHG-021 Argentine regulation
- Given a project in Argentina, when the design basis is issued, then compliance with Decreto 351/79 Annex VII and the
  applicable IRAM standards is checked, article by article.
- Blocked until the texts are in the library.

## CHG-022 Foam systems
- Given a flammable liquid hazard, when foam is chosen, then the application rate, duration and concentrate quantity
  come from NFPA 11 or NFPA 16.
- Blocked until NFPA 11 and 16 are in the library.

## CHG-023 Equipment specifications and listing
- Given the designed equipment, when the specifications are issued, then each item states the listing it needs and
  the design values it must meet.

## CHG-024 European standard set
- Given a project in Europe, when a method is chosen, then the EN standard applies and its method is declared in the
  module manifest, never borrowed from NFPA.
- Blocked until a project needs it and the standards are in the library.
