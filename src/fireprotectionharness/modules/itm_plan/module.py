"""Plugin facade of the maintenance plan."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.formatting import table_row
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.itm_plan import domain, parameters

TABLE = "nfpa25-itm"
GRIDS = ("sprinklers", "standpipes", "private_mains", "fire_pump", "water_tank", "valves")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(norm):
    return {g: norm.rows(TABLE, g) for g in GRIDS}


class ItmPlanModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, requirements.get("pump.selection"), norm_inputs(norm))
        result["source"] = norm.source(TABLE)
        return result

    def outputs(self, p, r):
        plan = [dict(system=b["system"], activity=x["activity"], item=x["item"], frequency=x["frequency"], clause=x["clause"])
                for b in r["blocks"] for x in b["rows"]]
        return [Output("itm.plan", plan, "-", "calculated")]

    def markers(self, p, r):
        w = words()
        translate = lambda group, text: w[group].get(text, text)  # noqa: E731
        parts = []
        for b in r["blocks"]:
            lines = [f"## {w['systems'][b['system']]}", "", table_row(*w["headers"]), "|---|---|---|---|---|"]
            lines += [table_row(w["activities"][x["activity"]], translate("items", x["item"]), translate("frequencies", x["frequency"]),
                                x["clause"], "") for x in b["rows"]]
            parts.append("\n".join(lines))
        features = ", ".join(w["features"][f] for f in r["features"]) or w["no_features"]
        return {"SYSTEMS": ", ".join(w["systems"][s] for s in p.systems), "FEATURES": features, "COUNT": str(r["activities"]),
                "PLAN": "\n\n".join(parts), "SOURCES": f"- {r['source']['title']}, {r['source']['clause']} ({r['source']['status']})"}

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "source"}
