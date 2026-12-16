"""Plugin facade of the acceptance tests."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, grouped, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.acceptance_tests import domain, parameters

TABLES = ("nfpa13-acceptance", "nfpa14-supply-and-acceptance", "nfpa24-acceptance", "nfpa20-acceptance", "nfpa20-pump-performance",
          "nfpa2001-acceptance", "nfpa72-acceptance")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def by_size(norm, grid, column):
    return {r["nominal_mm"]: r[column] for r in norm.rows("nfpa24-acceptance", grid)}


def norm_inputs(norm):
    return dict(nfpa13=norm.mapping("nfpa13-acceptance", "hydrostatic"), nfpa13_air=norm.mapping("nfpa13-acceptance", "air_test"),
                nfpa14=norm.mapping("nfpa14-supply-and-acceptance", "hydrostatic"), nfpa24=norm.mapping("nfpa24-acceptance", "hydrostatic"),
                flushing=by_size(norm, "flushing", "l_min"), suction_flushing=by_size(norm, "suction_flushing", "l_min"),
                allowance=by_size(norm, "allowance", "l_h_per_100_m"), points=norm.rows("nfpa20-acceptance", "flow_points"),
                controller=norm.mapping("nfpa20-acceptance", "controller"),
                performance=norm.mapping("nfpa20-pump-performance", "performance"),
                nfpa2001=norm.mapping("nfpa2001-acceptance", "acceptance"))


def sources(r, norm):
    return "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in (norm.source(t) for t in TABLES))


class AcceptanceTestsModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, requirements, norm_inputs(norm))
        result["sources"] = sources(result, norm)
        return result

    def outputs(self, p, r):
        summary = dict(working_bar=r["working_bar"], sprinkler_test_bar=(r.get("sprinklers") or {}).get("pressure_bar"),
                       standpipe_test_bar=(r.get("standpipes") or {}).get("pressure_bar"),
                       underground_test_bar=max((u["pressure_bar"] for u in r["underground"]), default=None),
                       pump_points=len((r.get("pump") or {}).get("rows", [])), alarm_devices=(r.get("alarm") or {}).get("devices"))
        return [Output("acceptance.tests", summary, "-", "calculated")]

    def markers(self, p, r):
        w = words()
        working = w["working_pump" if r["pumped"] else "working_static"].format(working=number(r["working_bar"]), static=number(p.max_static_bar),
                                                                                 source=p.static_source)
        return {"WORKING": working, "SPRINKLERS": self._sprinklers(r, w), "STANDPIPES": self._standpipes(r, w),
                "UNDERGROUND": self._underground(r, w), "PUMP": self._pump(r, w), "CLEAN_AGENT": self._agent(r, w),
                "ALARM": self._alarm(r, w), "SOURCES": r["sources"]}

    def _sprinklers(self, r, w):
        s = r.get("sprinklers")
        if s is None:
            return w["absent"]
        text = w["sprinkler_test"].format(pressure=number(s["pressure_bar"], 1), hours=compact(s["duration_h"]))
        if s["air"]:
            text += " " + w["air_test"].format(pressure=number(s["air"]["test_bar"], 1), hours=compact(s["air"]["duration_h"]),
                                                loss=number(s["air"]["max_loss_bar"], 1))
        return text

    def _standpipes(self, r, w):
        s = r.get("standpipes")
        return w["absent"] if s is None else w["standpipe_test"].format(pressure=number(s["pressure_bar"], 1), hours=compact(s["duration_h"]))

    def _underground(self, r, w):
        if not r["underground"]:
            return w["absent"]
        lines = [table_row(*w["underground_headers"]), "|---|---:|---:|---:|---:|---:|---:|---|"]
        for u in r["underground"]:
            lines.append(table_row(u["id"], compact(u["nominal_mm"]), number(u["length_m"], 1), number(u["working_bar"]),
                                   number(u["pressure_bar"], 1), grouped(u["flush_l_min"]) if u["flush_l_min"] else "–",
                                   number(u["makeup_l_h"], 2) if u["makeup_l_h"] is not None else "–", ""))
        return "\n".join(lines)

    def _pump(self, r, w):
        x = r.get("pump")
        if x is None:
            return w["absent"]
        lines = [table_row(*w["pump_headers"]), "|---|---:|---|---:|---|"]
        lines += [table_row(w["points"][row["point"]], grouped(row["flow_l_min"]), w["bounds"][row["bound"]], number(row["net_bar"]), "")
                  for row in x["rows"]]
        c = x["controller"]
        text = "\n".join(lines) + "\n\n" + w["controller"].format(auto=c["automatic_starts"], manual=c["manual_starts"],
                                                                  total=compact(c["total_run_min"]))
        if x["electric"]:
            text += " " + w["electric_run"].format(minutes=compact(c["electric_run_min"]))
        if x["suction_flush_l_min"] is not None:
            text += " " + w["suction_flush"].format(flow=grouped(x["suction_flush_l_min"]))
        return text

    def _agent(self, r, w):
        a = r.get("clean_agent")
        if a is None:
            return w["absent"]
        return w["clean_agent"].format(enclosures=", ".join(a["enclosures"]), pipe=number(a["pipe_test_bar"]),
                                       hold=compact(a["pipe_hold_ratio"] * 100), minutes=compact(a["pipe_hold_min"]),
                                       retention=compact(a["retention_ratio"] * 100), retention_min=compact(a["retention_min"]),
                                       standby=compact(a["standby_h"]))

    def _alarm(self, r, w):
        a = r.get("alarm")
        return w["absent"] if a is None else w["alarm"].format(devices=a["devices"])

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}
