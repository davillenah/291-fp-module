"""Plugin facade of the power study: battery, notification circuits and loops."""
from dataclasses import dataclass
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.loop_and_battery import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


@dataclass(frozen=True)
class Results:
    battery: dict
    circuits: tuple
    loops: tuple
    panel_voltage_v: float
    allowable_drop_v: float
    allowable_drop_pct: float


class LoopAndBatteryModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        criteria = requirements["design.criteria"]
        battery, notification = criteria["battery"], criteria["notification"]
        rho = p.resistivity_ohm_mm2_m or domain.COPPER_RESISTIVITY_OHM_MM2_M
        pct = notification["allowable_drop_pct"]
        panel = notification["panel_voltage_v"]
        return Results(domain.battery_capacity_ah(p.standby_a, battery["standby_h"], p.alarm_a, battery["alarm_h"], battery["ageing_factor"]),
                       tuple(domain.circuit_check(c, panel, pct, rho) for c in p.circuits), tuple(domain.loop_check(l) for l in p.loops),
                       panel, round(panel - notification["appliance_min_voltage_v"], 4), round(pct, 4))

    def outputs(self, p, r):
        return [Output("battery.capacity_ah", r.battery["capacity_ah"], "Ah", "calculated"),
                Output("notification.circuits", [dict(c) for c in r.circuits], "-", "calculated"),
                Output("loops.checks", [dict(l) for l in r.loops], "-", "calculated")]

    def markers(self, p, r):
        w, b = words(), r.battery
        return {"STANDBY_AH": compact(b["standby_ah"]), "ALARM_AH": compact(b["alarm_ah"]), "CAPACITY_AH": compact(b["capacity_ah"]),
                "AGEING_FACTOR": compact(b["ageing_factor"]), "PANEL_VOLTAGE": compact(r.panel_voltage_v),
                "ALLOWABLE_DROP": compact(r.allowable_drop_v), "ALLOWABLE_PCT": compact(r.allowable_drop_pct),
                "CIRCUIT_TABLE": self._circuits(r, w), "LOOP_TABLE": self._loops(r, w)}

    @staticmethod
    def _circuits(r, w):
        if not r.circuits:
            return w["no_circuits"]
        lines = [table_row(w["circuit"], w["current"], w["length"], w["section"], w["drop"], w["end_voltage"], w["max_length"], w["verdict"]),
                 "|---|---|---|---|---|---|---|---|"]
        for c in r.circuits:
            lines.append(table_row(c["id"], compact(c["current_a"]), compact(c["length_m"]), compact(c["section_mm2"]),
                                   f"{compact(c['drop_v'])} ({compact(c['drop_pct'])} %)", compact(c["end_voltage_v"]),
                                   w["dash"] if c["max_length_m"] is None else compact(c["max_length_m"]), w["complies"] if c["ok"] else w["fails"]))
        return "\n".join(lines)

    @staticmethod
    def _loops(r, w):
        if not r.loops:
            return w["no_loops"]
        lines = [table_row(w["loop"], w["devices"], w["length"], w["resistance"], w["verdict"]), "|---|---|---|---|---|"]
        for l in r.loops:
            cell = lambda name: f"{compact(l['checks'][name]['value'])} / {compact(l['checks'][name]['limit'])}"  # noqa: E731
            lines.append(table_row(l["id"], cell("devices"), cell("length_m"), cell("resistance_ohm"), w["complies"] if l["ok"] else w["fails"]))
        return "\n".join(lines)

    def serialize(self, p, r):
        return dict(battery=r.battery, circuits=[dict(c) for c in r.circuits], loops=[dict(l) for l in r.loops],
                    panel_voltage_v=r.panel_voltage_v, allowable_drop_v=r.allowable_drop_v, allowable_drop_pct=r.allowable_drop_pct)

    def blockers(self, p, r):
        w = words()
        return [f"{c['id']}: {w['circuit_fails']} ({compact(c['drop_pct'])} % > {compact(c['max_drop_pct'])} %)" for c in r.circuits if not c["ok"]] + \
               [f"{l['id']}: {w['loop_fails']}" for l in r.loops if not l["ok"]]
