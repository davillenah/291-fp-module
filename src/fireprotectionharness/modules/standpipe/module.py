"""Plugin facade of the standpipe hydraulics."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.formatting import compact, grouped, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.standpipe import domain, parameters

TABLES = ("nfpa14-class-i", "nfpa13-hazen-williams-c", "nfpa13-hydraulics")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(p, norm):
    c_values = {r["pipe"]: r["value"] for r in norm.rows("nfpa13-hazen-williams-c", "c")}
    unknown = sorted({s.pipe for s in p.segments} - set(c_values))
    if unknown:
        raise ParameterError(f"standpipe.critical_path.pipe: {unknown[0]!r} is not one of {', '.join(sorted(c_values))}")
    return norm.mapping("nfpa14-class-i", "class_i"), c_values, norm.mapping("nfpa13-hydraulics", "hydraulics")["hw_si_constant"]


class StandpipeModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        rules, c_values, constant = norm_inputs(p, norm)
        result = domain.run(p, rules, c_values, constant)
        result["rules"], result["sources"] = rules, [norm.source(t) for t in TABLES]
        return result

    def outputs(self, p, r):
        return [Output("standpipe.demand", dict(flow_l_min=r["flow_l_min"], pressure_bar=r["pressure_bar"]), "-", "calculated")]

    def markers(self, p, r):
        w, rules = words(), r["rules"]
        lines = [table_row(*w["headers"]), "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for x in r["rows"]:
            lines.append(table_row(x["id"], grouped(x["flow_l_min"]), compact(x["diameter_mm"]), str(x["c"]), number(x["length_m"], 1),
                                   number(x["friction_bar_per_m"] * 100), number(x["friction_bar"], 3), number(x["elevation_bar"], 3),
                                   number(x["pressure_out_bar"]), w["adds"][x["adds"]]))
        return {"SPRINKLERED": w["sprinklered" if p.sprinklered else "not_sprinklered"], "FLOOR_AREA": grouped(p.floor_area_m2),
                "OUTLET_FLOW": grouped(rules["outlet_flow_l_min"]), "OUTLET_PRESSURE": number(rules["min_outlet_pressure_bar"], 1),
                "ADDITIONAL": grouped(rules["additional_standpipe_l_min"]), "LARGE_AREA": grouped(rules["large_floor_area_m2"]),
                "SECOND_LARGE": grouped(rules["second_standpipe_large_unsprinklered_l_min"]), "CAP": grouped(r["cap_l_min"]),
                "VALVE_LOSS": number(p.hose_valve_loss_bar), "VALVE_SOURCE": p.valve_source, "TABLE": "\n".join(lines),
                "FLOW": grouped(r["flow_l_min"]), "PRESSURE": number(r["pressure_bar"]), "STANDPIPES": str(r["standpipes"]),
                "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        return []
