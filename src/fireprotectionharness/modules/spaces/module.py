"""Plugin facade of the spaces: it checks the building model and publishes the flat list of spaces."""
from dataclasses import dataclass
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.spaces import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    spaces: tuple
    floor_area_m2: float
    by_floor: dict


class SpacesModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        records = domain.flat_spaces(p.floors)
        return Results(tuple(records), domain.floor_area_m2(records), domain.area_by_floor(records))

    def outputs(self, p, r):
        return [Output("spaces.list", [dict(s) for s in r.spaces], "-", "input"),
                Output("spaces.floor_area_m2", r.floor_area_m2, "m2", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [table_row(w["space"], w["name"], w["size"], w["height"], w["ceiling"], w["zone"], w["environment"]),
                 "|---|---|---|---|---|---|---|"]
        for s in r.spaces:
            lines.append(table_row(s["id"], s["name"], f"{compact(s['length_m'])} × {compact(s['width_m'])}",
                                   compact(s["ceiling_height_m"]), w["ceiling_type"][s["ceiling_type"]], s["zone"],
                                   ", ".join(w["tag"][t] for t in s["environment"]) or w["dash"]))
        floors = [table_row(floor, compact(area)) for floor, area in r.by_floor.items()]
        return {"SPACE_TABLE": "\n".join(lines), "FLOOR_TABLE": "\n".join([table_row(w["floor"], w["area"]), "|---|---|", *floors]),
                "SPACE_COUNT": str(len(r.spaces)), "FLOOR_COUNT": str(len(r.by_floor)),
                "TOTAL_AREA": compact(r.floor_area_m2)}

    def serialize(self, p, r):
        return dict(spaces=[dict(s) for s in r.spaces], floor_area_m2=r.floor_area_m2, area_by_floor=r.by_floor)
