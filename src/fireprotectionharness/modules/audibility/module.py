"""Plugin facade of the audibility study."""
from dataclasses import dataclass
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.audibility import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    areas: tuple
    worst_margin_db: float
    margin_above_ambient_db: float
    minimum_db: object


class AudibilityModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        criteria = requirements["design.criteria"]["audibility"]
        areas = tuple(domain.area_check(a, criteria) for a in p.areas)
        return Results(areas, min(a["margin_db"] for a in areas), criteria["margin_above_ambient_db"], criteria["minimum_db"])

    def outputs(self, p, r):
        return [Output("audibility.areas", [dict(a) for a in r.areas], "-", "calculated"),
                Output("audibility.worst_margin_db", r.worst_margin_db, "dB", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [table_row(w["area"], w["ambient"], w["required"], w["level"], w["margin"], w["max_distance"], w["verdict"]), "|---|---|---|---|---|---|---|"]
        for a in r.areas:
            lines.append(table_row(a["id"], compact(a["ambient_db"]), compact(a["required_db"]), compact(a["level_db"]), compact(a["margin_db"]),
                                   compact(a["max_distance_m"]), w["complies"] if a["ok"] else w["fails"]))
        failing = [a["id"] for a in r.areas if not a["ok"]]
        return {"AREA_TABLE": "\n".join(lines), "MARGIN": compact(r.margin_above_ambient_db),
                "MINIMUM": w["none"] if r.minimum_db is None else compact(r.minimum_db),
                "WORST": compact(r.worst_margin_db), "FAILING": ", ".join(failing) or w["none"]}

    def serialize(self, p, r):
        return dict(areas=[dict(a) for a in r.areas], worst_margin_db=r.worst_margin_db,
                    assumption="free-field spreading; walls and room acoustics are not modelled")

    def blockers(self, p, r):
        w = words()
        return [f"{a['id']}: {w['below']} ({compact(a['level_db'])} dB < {compact(a['required_db'])} dB)" for a in r.areas if not a["ok"]]
