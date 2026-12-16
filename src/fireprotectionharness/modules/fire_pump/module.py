"""Plugin facade of the fire pump selection."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import grouped, number
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.fire_pump import domain, parameters

TABLES = ("nfpa20-pump-capacities", "nfpa20-pump-performance")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(norm):
    capacities = sorted(r["l_min"] for r in norm.rows("nfpa20-pump-capacities", "capacities"))
    return capacities, norm.mapping("nfpa20-pump-performance", "performance")


class FirePumpModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, requirements["sprinklers.demand"], requirements["water.demand"], *norm_inputs(norm))
        result["limits"] = norm_inputs(norm)[1]
        result["sources"] = [norm.source(t) for t in TABLES]
        return result

    def outputs(self, p, r):
        c = r["chosen"] or {}
        return [Output("pump.selection", dict(rated_l_min=c.get("rated_l_min"), rated_net_bar=c.get("rated_net_bar"),
                                              demand_l_min=r["flow_l_min"], required_net_bar=r["required_net_bar"]),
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
                "SELECTION": selection, "SHUTOFF": shutoff,
                "SOURCES": "\n".join(f"- {x['title']}, {x['clause']} ({x['status']})" for x in r["sources"])}

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w, found = words(), []
        if r["chosen"] is None:
            found.append(w["none_fits"])
        elif not r["shutoff"]["ok"]:
            found.append(w["shutoff_blocker"])
        return found
