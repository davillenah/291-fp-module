"""Plugin facade of the water supply."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.formatting import compact, grouped, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.water_supply import domain, parameters

TABLES = ("nfpa13-hose-allowance", "nfpa14-supply-and-acceptance", "nfpa22-tank-capacity", "nfpa24-mains",
          "nfpa13-hazen-williams-c", "nfpa13-hydraulics")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(p, norm):
    c_values = {r["pipe"]: r["value"] for r in norm.rows("nfpa13-hazen-williams-c", "c")}
    if p.main is not None and p.main.pipe not in c_values:
        raise ParameterError(f"water-supply.private_main.pipe: {p.main.pipe!r} is not one of {', '.join(sorted(c_values))}")
    return dict(standpipe_duration_min=norm.mapping("nfpa14-supply-and-acceptance", "supply")["duration_min"],
                standard_sizes=[r["m3"] for r in norm.rows("nfpa22-tank-capacity", "standard_sizes")],
                max_fill_hours=norm.mapping("nfpa22-tank-capacity", "rules")["max_fill_hours"],
                min_hydrant_main_mm=norm.mapping("nfpa24-mains", "mains")["min_hydrant_main_mm"],
                c_values=c_values, hw_constant=norm.mapping("nfpa13-hydraulics", "hydraulics")["hw_si_constant"])


class WaterSupplyModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        values = norm_inputs(p, norm)
        result = domain.run(p, requirements["water.demand"], requirements.get("standpipe.demand"), values)
        result["norm"] = {k: v for k, v in values.items() if k != "c_values"}
        result["sources"] = [norm.source(t) for t in TABLES]
        return result

    def outputs(self, p, r):
        g, t, m = r["reserve"]["governing"], r["tank"], r["main"]
        return [Output("supply.reserve", dict(required_m3=g["volume_m3"], duration_min=g["duration_min"], flow_l_min=g["flow_l_min"],
                                            net_required_m3=t["net_required_m3"], tank_m3=t["adopted_m3"],
                                            main_nominal_mm=None if m is None else p.main.nominal_mm,
                                            main_loss_bar=None if m is None else m["loss_bar"]), "-", "calculated")]

    def markers(self, p, r):
        w, t, f, g = words(), r["tank"], r["filling"], r["reserve"]["governing"]
        lines = [table_row(*w["reserve_headers"]), "|---|---:|---:|---:|"]
        lines += [table_row(w["demands"][x["id"]], grouped(x["flow_l_min"]), compact(x["duration_min"]), number(x["volume_m3"], 1))
                  for x in r["reserve"]["rows"]]
        declared = w["declared"].format(capacity=number(p.net_capacity_m3, 1)) if p.net_capacity_m3 is not None else w["standard"]
        tank_text = (w["tank_ok" if t["ok"] else "tank_short"].format(adopted=number(t["adopted_m3"], 1) if t["adopted_m3"] else "–",
                                                                        net=number(t["net_required_m3"], 1)))
        return {"RESERVE_TABLE": "\n".join(lines), "GOVERNING": w["demands"][g["id"]], "REQUIRED": number(g["volume_m3"], 1),
                "DURATION": compact(g["duration_min"]), "AUTOMATIC": grouped(p.automatic_refill_l_min), "FILL": grouped(p.fill_l_min),
                "REFILL_SOURCE": p.refill_source, "TANK_SOURCE": p.tank_source, "DECLARED": declared,
                "STANDPIPE_DURATION": compact(r["norm"]["standpipe_duration_min"]), "MAX_HOURS": compact(r["norm"]["max_fill_hours"]),
                "MIN_HYDRANT": compact(r["norm"]["min_hydrant_main_mm"]), "NET": number(t["net_required_m3"], 1),
                "STANDARD": number(t["standard_m3"], 2) if t["standard_m3"] else w["no_standard"], "TANK": tank_text,
                "FILL_TEXT": w["fill_ok" if f["ok"] else "fill_slow"].format(hours=number(f["hours"], 1), limit=compact(r["norm"]["max_fill_hours"])),
                "MAIN": self._main(p, r, w), "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    def _main(self, p, r, w):
        m = r["main"]
        if m is None:
            return w["no_main"]
        text = w["main"].format(nominal=compact(p.main.nominal_mm), diameter=compact(p.main.diameter_mm), c=m["c"],
                                length=number(p.main.length_m + p.main.equivalent_length_m, 1), flow=grouped(m["flow_l_min"]),
                                friction=number(m["friction_bar"], 3), elevation=number(m["elevation_bar"], 3),
                                loss=number(m["loss_bar"], 2), velocity=number(m["velocity_m_s"], 2))
        if p.main.supplies_hydrants:
            text += " " + w["hydrant_ok" if m["size_ok"] else "hydrant_small"].format(minimum=compact(r["norm"]["min_hydrant_main_mm"]))
        return text

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w, found = words(), []
        if not r["tank"]["ok"]:
            found.append(w["tank_blocker"])
        if not r["filling"]["ok"]:
            found.append(w["fill_blocker"])
        if r["main"] is not None and not r["main"]["size_ok"]:
            found.append(w["hydrant_blocker"])
        return found
