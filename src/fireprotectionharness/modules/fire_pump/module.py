"""Plugin facade of the fire pump selection."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, grouped, number
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.fire_pump import domain, parameters

TABLES = ("nfpa20-pump-capacities", "nfpa20-pump-performance", "nfpa20-pump-data", "nfpa20-pressure-maintenance")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(norm):
    capacities = sorted(r["l_min"] for r in norm.rows("nfpa20-pump-capacities", "capacities"))
    return capacities, norm.mapping("nfpa20-pump-performance", "performance")


def assembly_inputs(norm):
    return norm.rows("nfpa20-pump-data", "sizes"), norm.mapping("nfpa20-pressure-maintenance", "jockey")


class FirePumpModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, requirements["sprinklers.demand"], requirements["water.demand"], *norm_inputs(norm),
                            *assembly_inputs(norm))
        result["limits"], result["rules"] = norm_inputs(norm)[1], assembly_inputs(norm)[1]
        result["sources"] = [norm.source(t) for t in TABLES]
        return result

    def outputs(self, p, r):
        c = r["chosen"] or {}
        a, j, s = r["assembly"] or {}, r["jockey"] or {}, r["shutoff"] or {}
        return [Output("pump.selection", dict(rated_l_min=c.get("rated_l_min"), rated_net_bar=c.get("rated_net_bar"),
                                              demand_l_min=r["flow_l_min"], required_net_bar=r["required_net_bar"],
                                              shutoff_bar=s.get("pressure_bar"), max_suction_bar=p.max_suction_bar,
                                              driver=p.driver, suction_mm=a.get("suction_mm"), discharge_mm=a.get("discharge_mm"),
                                              jockey_min_l_min=j.get("min_flow_l_min"), jockey_stop_bar=j.get("stop_bar"),
                                              jockey_start_bar=j.get("start_bar"), pump_start_bar=j.get("pump_start_bar")),
                       "-", "calculated")]

    def markers(self, p, r):
        w, c, s, lim = words(), r["chosen"], r["shutoff"], r["limits"]
        selection = w["none_fits"] if c is None else w["selection"].format(
            rated=grouped(c["rated_l_min"]), ratio=number(c["flow_ratio"] * 100, 0), fraction=number(c["head_fraction"] * 100, 0),
            pressure=number(c["rated_net_bar"]))
        shutoff = "" if s is None else w["shutoff_ok" if s["ok"] else "shutoff_fails"].format(
            churn=number(s["pressure_bar"]), rating=number(p.system_rating_bar), source=p.rating_source)
        return {"PUMP_FLOW": grouped(r["flow_l_min"]),
                "HOSE_CLAUSE": w["with_hose" if p.serves_inside_hose else "without_hose"],
                "SPRINKLER_PRESSURE": number(r["discharge_bar"] - p.discharge_losses_bar), "LOSSES": number(p.discharge_losses_bar),
                "DISCHARGE": number(r["discharge_bar"]), "MIN_SUCTION": number(p.min_suction_bar), "MAX_SUCTION": number(p.max_suction_bar),
                "SUCTION_SOURCE": p.suction_source, "REQUIRED_NET": number(r["required_net_bar"]),
                "MAX_RATIO": number(lim["max_demand_to_rated_flow"] * 100, 0), "MIN_NET": number(lim["min_rated_net_pressure_bar"], 1),
                "OVERLOAD": number(lim["overload_flow_ratio"] * 100, 0), "HEAD_OVERLOAD": number(lim["min_head_ratio_at_overload"] * 100, 0),
                "SHUTOFF_RATIO": number(lim["max_shutoff_head_ratio"] * 100, 0),
                "SELECTION": selection, "SHUTOFF": shutoff, "DRIVER": w["drivers"][p.driver],
                "ASSEMBLY": self._assembly(r, w), "JOCKEY_MIN": number(r["rules"]["min_flow_l_min"], 1),
                "JOCKEY_STEP": number(r["rules"]["start_below_stop_bar"]), "PUMP_STEP": number(r["rules"]["pump_start_below_jockey_bar"]), "JOCKEY": self._jockey(p, r, w), "LEAKAGE_SOURCE": p.maintenance.source,
                "SOURCES": "\n".join(f"- {x['title']}, {x['clause']} ({x['status']})" for x in r["sources"])}

    def _assembly(self, r, w):
        a = r["assembly"]
        if a is None:
            return w["no_assembly"]
        return w["assembly"].format(suction=compact(a["suction_mm"]), discharge=compact(a["discharge_mm"]),
                                    relief=compact(a["relief_valve_mm"]), relief_discharge=compact(a["relief_discharge_mm"]),
                                    meter=compact(a["meter_mm"]))

    def _jockey(self, p, r, w):
        j = r["jockey"]
        if j is None:
            return ""
        text = w["jockey"].format(flow=number(j["min_flow_l_min"], 1), leakage=number(p.maintenance.normal_leakage_l_min, 1),
                                  churn=number(j["churn_net_bar"]), static=number(p.maintenance.min_static_suction_bar),
                                  stop=number(j["stop_bar"]), start=number(j["start_bar"]), pump=number(j["pump_start_bar"]))
        text += " " + w["churn_certified" if j["certified"] else "churn_bound"]
        if j["max_flow_l_min"] is not None:
            text += " " + w["jockey_small" if j["flow_ok"] else "jockey_large"].format(sprinkler=number(j["max_flow_l_min"], 1))
        return text

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w, found = words(), []
        if r["chosen"] is None:
            found.append(w["none_fits"])
        elif not r["shutoff"]["ok"]:
            found.append(w["shutoff_blocker"])
        if r["jockey"] is not None and not r["jockey"]["flow_ok"]:
            found.append(w["jockey_blocker"])
        return found
