"""Plugin facade of the detector layout: it reads the norm tables and the selection rule and assembles the results."""
from dataclasses import dataclass
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.detector_layout import domain, parameters

RULES = Path(__file__).parent / "selection_rules.json"
COVERAGE_TABLES = {"nfpa72": ("nfpa72-smoke-coverage",), "bs5839_1": ("bs5839-smoke-coverage", "bs5839-heat-coverage")}


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def reference(norm):
    """The coverage values of the norm tables arranged as standard -> detector -> entry."""
    heights = {row["class"]: row["value"] for row in norm.rows("bs5839-heat-coverage", "max_ceiling_height_m")}
    return {"nfpa72": {"smoke": norm.mapping("nfpa72-smoke-coverage", "smoke")},
            "bs5839_1": {"smoke": norm.mapping("bs5839-smoke-coverage", "smoke"),
                         "heat": {**norm.mapping("bs5839-heat-coverage", "heat"), "max_ceiling_height_m": heights}}}


@dataclass(frozen=True)
class Results:
    standard: str
    rooms: tuple
    excluded: tuple
    devices: tuple
    totals: dict
    zones: dict
    zone_rows: tuple
    boq: tuple
    sources: tuple


class DetectorLayoutModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        standard, criteria = requirements["design.standard"], requirements["design.criteria"]
        norm, rules = NormTables.load(), read_json(RULES)
        designs = [domain.design_space(s, standard, reference(norm), rules) for s in requirements["spaces.list"]]
        rooms = tuple(d for d in designs if "excluded" not in d)
        excluded = tuple(d for d in designs if "excluded" in d)
        found = domain.devices(rooms)
        totals = domain.totals(rooms)
        return Results(standard, rooms, excluded, tuple(found), totals,
                       domain.zone_check(domain.zone_areas(rooms), criteria["zones_max_area_m2"]),
                       tuple(domain.zone_schedule(found)), tuple(domain.bill_of_quantities(totals["by_type"])),
                       tuple(norm.source(t) for t in COVERAGE_TABLES[standard]))

    def outputs(self, p, r):
        layout = [{k: v for k, v in room.items() if k != "layout"} | {"layout": {k: v for k, v in room["layout"].items() if k != "positions"}}
                  for room in r.rooms]
        return [Output("detectors.layout", layout, "-", "calculated"),
                Output("detectors.schedule", [dict(d) for d in r.devices], "-", "calculated"),
                Output("detectors.totals", dict(r.totals), "-", "calculated"),
                Output("detectors.boq", [dict(b) for b in r.boq], "-", "calculated"),
                Output("zones.schedule", [dict(z) for z in r.zone_rows], "-", "calculated"),
                Output("zones.check", dict(r.zones), "-", "calculated")]

    def markers(self, p, r):
        w = words()
        return {"STANDARD": w["standard"][r.standard], "ROOM_TABLE": self._rooms(r, w), "TOTALS": self._totals(r, w),
                "ZONE_TABLE": self._zones(r, w), "DEVICE_TABLE": self._devices(r, w), "BOQ_TABLE": self._boq(r, w),
                "NOT_DESIGNED": self._excluded(r, w), "NORM_TABLE": "; ".join(f"{s['title']} ({s['status']})" for s in r.sources),
                "ZONE_LIMIT": compact(r.zones["max_area_m2"])}

    @staticmethod
    def _rooms(r, w):
        lines = [table_row(w["space"], w["detector"], w["reason"], w["radius"], w["grid"], w["count"], w["max_distance"]), "|---|---|---|---|---|---|---|"]
        for room in r.rooms:
            grid, rule = room["layout"], room["coverage"]
            lines.append(table_row(room["id"], w["type"][room["selection"]["detector"]], w["why"][room["selection"]["reason"]],
                                   compact(rule["radius_m"]), f"{grid['nx']} × {grid['ny']}", grid["count"], compact(grid["max_distance_m"])))
        return "\n".join(lines)

    @staticmethod
    def _totals(r, w):
        parts = [f"{w['type'][kind]}: {count}" for kind, count in sorted(r.totals["by_type"].items())]
        return f"{r.totals['detectors']} ({'; '.join(parts) or w['none']})"

    @staticmethod
    def _zones(r, w):
        lines = [table_row(w["zone"], w["area"], w["devices"], w["verdict"]), "|---|---|---|---|"]
        devices = {z["zone"]: z["devices"] for z in r.zone_rows}
        for zone, row in r.zones["zones"].items():
            lines.append(table_row(zone, compact(row["area_m2"]), devices.get(zone, 0), w["complies"] if row["ok"] else w["fails"]))
        return "\n".join(lines)

    @staticmethod
    def _devices(r, w):
        lines = [table_row(w["tag"], w["space"], w["zone"], w["detector"], "x (m)", "y (m)"), "|---|---|---|---|---|---|"]
        lines += [table_row(d["tag"], d["space"], d["zone"], w["type"][d["type"]], compact(d["x_m"]), compact(d["y_m"])) for d in r.devices]
        return "\n".join(lines)

    @staticmethod
    def _boq(r, w):
        lines = [table_row(w["item"], w["description"], w["unit"], w["quantity"]), "|---|---|---|---|"]
        lines += [table_row(b["item_id"], w["boq"][b["type"]], b["unit"], b["quantity"]) for b in r.boq]
        return "\n".join(lines)

    @staticmethod
    def _excluded(r, w):
        if not r.excluded:
            return w["none"]
        return "; ".join(f"{e['id']} ({w['excluded'][e['excluded']]}: {', '.join(w['tags'].get(x, x) for x in e['tags'])})" for e in r.excluded)

    def serialize(self, p, r):
        return dict(standard=r.standard, rooms=[dict(room) for room in r.rooms], excluded=[dict(e) for e in r.excluded],
                    devices=[dict(d) for d in r.devices], totals=r.totals, zones=r.zones, zone_schedule=[dict(z) for z in r.zone_rows],
                    boq=[dict(b) for b in r.boq], norm=list(r.sources),
                    assumptions=["flat ceiling, rectangular room, no obstructions, beams or partitions; detectors at the centre of each cell"])

    def blockers(self, p, r):
        w = words()
        found = [f"{e['id']}: {w['excluded'][e['excluded']]} ({', '.join(w['tags'].get(x, x) for x in e['tags'])})" for e in r.excluded]
        found += [f"{room}: {w['over_height']}" for room in r.totals["over_height"]]
        found += [f"{zone}: {w['zone_over']}" for zone, row in r.zones["zones"].items() if not row["ok"]]
        return found
