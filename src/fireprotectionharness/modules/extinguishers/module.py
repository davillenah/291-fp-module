"""Plugin facade of the portable extinguishers."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.extinguishers import domain, parameters

TABLES = ("nfpa10-class-a", "nfpa10-class-b")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class ExtinguishersModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        rows_a = {r["hazard"]: r for r in norm.rows("nfpa10-class-a", "class_a")}
        rows_b = norm.rows("nfpa10-class-b", "class_b")
        floors = []
        for floor, area in domain.floor_areas(requirements["spaces.list"]).items():
            declared = p.floors.get(floor, {})
            hazard = declared.get("hazard") or p.hazard
            row = rows_a[hazard]
            travel = declared.get("max_travel_m")
            floors.append(dict(domain.class_a(area, p.rating_a, row), floor=floor, hazard=hazard, max_travel_m=travel,
                               travel_limit_m=row["max_travel_m"], travel_ok=None if travel is None else travel <= row["max_travel_m"]))
        return dict(floors=floors, class_b=[domain.class_b(b, rows_b) for b in p.class_b],
                    sources=[norm.source(t) for t in TABLES])

    def outputs(self, p, r):
        return [Output("extinguishers.count", {f["floor"]: f["count"] for f in r["floors"]}, "-", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [table_row(*w["a_headers"]), "|---|---|---:|---:|---:|---|---|"]
        for f in r["floors"]:
            travel = w["travel_open"] if f["max_travel_m"] is None else \
                f"{number(f['max_travel_m'], 1)} / {number(f['travel_limit_m'], 1)} ({w['complies'] if f['travel_ok'] else w['fails']})"
            lines.append(table_row(f["floor"], w["hazards"][f["hazard"]], number(f["area_m2"], 1), number(f["per_extinguisher_m2"], 0),
                                   str(f["count"]), w["complies"] if f["rating_ok"] else w["fails"], travel))
        b_lines = w["no_class_b"]
        if r["class_b"]:
            rows = [table_row(*w["b_headers"]), "|---|---|---:|---:|---:|---|"]
            for b in r["class_b"]:
                rows.append(table_row(b["id"], w["hazards"][b["hazard"]], number(b["travel_m"], 1), f"{b['rating_b']}-B",
                                      w["dash"] if b["needed_b"] is None else f"{b['needed_b']}-B", w["complies"] if b["ok"] else w["fails"]))
            b_lines = "\n".join(rows)
        return {"HAZARD": w["hazards"][p.hazard], "RATING": f"{p.rating_a}-A", "SOURCE": p.source, "A_TABLE": "\n".join(lines),
                "B_TABLE": b_lines, "TOTAL": str(sum(f["count"] for f in r["floors"])),
                "TRAVEL_NOTE": w["travel_note"] if any(f["max_travel_m"] is None for f in r["floors"]) else "",
                "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w = words()
        return [f"{f['floor']}: {w['rating_blocker']}" for f in r["floors"] if not f["rating_ok"]] + \
               [f"{f['floor']}: {w['travel_blocker']}" for f in r["floors"] if f["travel_ok"] is False] + \
               [f"{b['id']}: {w['b_blocker']}" for b in r["class_b"] if not b["ok"]]
