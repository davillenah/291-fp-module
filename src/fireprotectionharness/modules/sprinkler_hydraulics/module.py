"""Plugin facade of the sprinkler hydraulics."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.formatting import compact, grouped, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.sprinkler_hydraulics import domain, parameters

TABLES = ("nfpa13-density-area", "nfpa13-hose-allowance", "nfpa13-hazen-williams-c", "nfpa13-hydraulics")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(p, norm):
    """The values of NFPA 13 the calculation takes, from the stored tables."""
    row = next(r for r in norm.rows("nfpa13-density-area", "criteria") if r["hazard"] == p.hazard)
    criteria = (row["density_280_mm_min"], row["area_280_m2"]) if p.area_280 else (row["density_mm_min"], row["area_m2"])
    group = p.hazard.split("_")[0]
    hose = next(r for r in norm.rows("nfpa13-hose-allowance", "allowance") if r["hazard"] == group)
    if p.inside_hose_l_min not in hose["inside_options_l_min"]:
        raise ParameterError(f"sprinkler-hydraulics.inside_hose_l_min: one of {hose['inside_options_l_min']} L/min")
    duration = hose["duration_min_lower"] if p.supervised else hose["duration_min_upper"]
    c_values = {r["pipe"]: r["value"] for r in norm.rows("nfpa13-hazen-williams-c", "c")}
    unknown = sorted({s.pipe for s in p.segments} - set(c_values))
    if unknown:
        raise ParameterError(f"sprinkler-hydraulics.critical_path.pipe: {unknown[0]!r} is not one of {', '.join(sorted(c_values))}")
    hydraulics = norm.mapping("nfpa13-hydraulics", "hydraulics")
    return criteria, (hose["total_l_min"], duration), c_values, hydraulics["hw_si_constant"], hydraulics["min_sprinkler_pressure_bar"]


class SprinklerHydraulicsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, *norm_inputs(p, norm))
        result["sources"] = [norm.source(t) for t in TABLES]
        return result

    def outputs(self, p, r):
        return [Output("sprinklers.demand", dict(flow_l_min=r["path"]["flow_l_min"], pressure_bar=r["path"]["pressure_bar"],
                                                 operating=r["path"]["operating"], remote_l_min=r["remote"]["flow_l_min"],
                                                 k_factor=p.k_factor),
                       "-", "calculated"),
                Output("water.demand", dict(flow_l_min=r["demand_l_min"], duration_min=r["duration_min"],
                                            volume_m3=r["volume_m3"], inside_hose_l_min=p.inside_hose_l_min), "-", "calculated")]

    def markers(self, p, r):
        w, remote = words(), r["remote"]
        return {"HAZARD": w["hazards"][p.hazard], "DENSITY": compact(r["density_mm_min"]), "AREA": compact(r["area_m2"]),
                "COVERAGE": compact(p.coverage_m2), "K_FACTOR": compact(p.k_factor), "SPRINKLER_SOURCE": p.sprinkler_source,
                "REQUIRED_SPRINKLERS": str(r["required_sprinklers"]), "REMOTE_FLOW": number(remote["flow_l_min"], 1),
                "REMOTE_PRESSURE": number(remote["pressure_bar"]), "BY_DENSITY": number(remote["by_density_l_min"], 1),
                "PATH_TABLE": self._path(r, w), "SPRINKLER_FLOW": grouped(r["path"]["flow_l_min"]),
                "SPRINKLER_PRESSURE": number(r["path"]["pressure_bar"]), "OPERATING": str(r["path"]["operating"]),
                "HOSE": compact(r["hose_l_min"]), "INSIDE_HOSE": compact(p.inside_hose_l_min),
                "DURATION": compact(r["duration_min"]), "DURATION_CLAUSE": w["supervised" if p.supervised else "not_supervised"],
                "DEMAND": grouped(r["demand_l_min"]), "VOLUME": number(r["volume_m3"], 1),
                "SUPPLY": self._supply(p, r, w), "PATH_NOTE": "" if r["path_complete"] else w["path_incomplete"].format(
                    operating=r["path"]["operating"], required=r["required_sprinklers"]),
                "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    @staticmethod
    def _path(r, w):
        lines = [table_row(*w["path_headers"]), "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for row in r["path"]["rows"]:
            lines.append(table_row(row["id"], number(row["flow_l_min"], 1), compact(row["diameter_mm"]), str(row["c"]),
                                   number(row["length_m"], 1), number(row["friction_bar_per_m"] * 100),
                                   number(row["friction_bar"], 3), number(row["elevation_bar"], 3),
                                   number(row["pressure_out_bar"]), number(row["velocity_m_s"])))
        return "\n".join(lines)

    @staticmethod
    def _supply(p, r, w):
        s = r["supply"]
        if s is None:
            return w["supply_open"]
        key = "supply_ok" if s["ok"] else "supply_fails"
        return w[key].format(static=compact(p.supply.static_bar), residual=compact(p.supply.residual_bar),
                             flow=compact(p.supply.flow_l_min), source=p.supply.source, demand=grouped(r["demand_l_min"]),
                             available=number(s["available_bar"]), required=number(r["path"]["pressure_bar"]),
                             margin=number(abs(s["margin_bar"])))

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w, found = words(), []
        if not r["path_complete"]:
            found.append(w["path_incomplete"].format(operating=r["path"]["operating"], required=r["required_sprinklers"]))
        if r["supply"] is not None and not r["supply"]["ok"]:
            found.append(w["supply_short"])
        return found
