"""Plugin facade of the cause-and-effect study."""
from dataclasses import dataclass
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.cause_and_effect import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    matrix: dict
    interfaces: tuple
    issues: tuple


class CauseAndEffectModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        zones = [row["zone"] for row in requirements["zones.schedule"]]
        domain.check_zones(p.interfaces, zones)
        matrix, issues = domain.build_matrix(zones, list(p.interfaces), requirements["design.evacuation_strategy"])
        return Results(matrix, tuple(domain.interface_list(p.interfaces)), tuple(issues))

    def outputs(self, p, r):
        return [Output("cause_effect.matrix", r.matrix, "-", "calculated"),
                Output("cause_effect.interface_list", [dict(i) for i in r.interfaces], "-", "calculated"),
                Output("cause_effect.issues", [dict(i) for i in r.issues], "-", "calculated")]

    def markers(self, p, r):
        w, m = words(), r.matrix
        return {"STRATEGY": w["strategy"][m["evacuation_strategy"]], "MATRIX_TABLE": self._matrix(m, w),
                "INTERFACE_TABLE": self._interfaces(r, w), "CAUSES": str(len(m["causes"])), "EFFECTS": str(len(m["effects"])),
                "CELLS": str(len(m["cells"])), "ISSUES": "; ".join(self._issue(i, w) for i in r.issues) or w["none"]}

    @staticmethod
    def _cell(cell, w):
        if cell is None:
            return ""
        timed = "" if cell["delay_s"] is None else f" {compact(cell['delay_s'])} s"
        extra = "" if cell["confirmation"] == "single" else f" ({w['confirmation'][cell['confirmation']]}{timed})"
        return w["action"][cell["action"]] + extra

    def _matrix(self, matrix, w):
        by = {(c["cause"], c["effect"]): c for c in matrix["cells"]}
        lines = [table_row(w["cause"], *[e["id"] for e in matrix["effects"]]), "|" + "---|" * (len(matrix["effects"]) + 1)]
        lines += [table_row(c["id"], *[self._cell(by.get((c["id"], e["id"])), w) for e in matrix["effects"]]) for c in matrix["causes"]]
        return "\n".join(lines)

    @staticmethod
    def _interfaces(r, w):
        if not r.interfaces:
            return w["no_interfaces"]
        lines = [table_row(w["id"], w["system"], w["direction"], w["signal"], w["owner"], w["trigger"], w["zones"], w["confirmation_label"], w["description"], w["test"]),
                 "|" + "---|" * 10]
        for i in r.interfaces:
            timed = "" if i["delay_s"] is None else f" {compact(i['delay_s'])} s"
            lines.append(table_row(i["id"], w["system_name"][i["system"]], w["direction_name"][i["direction"]], w["signal_name"][i["signal"]], i["owner"],
                                   w["trigger_name"][i["trigger"]], ", ".join(i["zones"]) or w["dash"], w["confirmation"][i["confirmation"]] + timed,
                                   i["description"], w["to_test"]))
        return "\n".join(lines)

    @staticmethod
    def _issue(issue, w):
        return w["issue"].format(id=issue["id"], strategy=w["strategy"][issue["strategy"]])

    def serialize(self, p, r):
        return dict(matrix=r.matrix, interface_list=[dict(i) for i in r.interfaces], issues=[dict(i) for i in r.issues])

    def blockers(self, p, r):
        w = words()
        return [self._issue(i, w) for i in r.issues]
