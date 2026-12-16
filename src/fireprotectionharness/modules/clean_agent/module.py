"""Plugin facade of the clean agent quantity."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.clean_agent import domain, parameters

TABLES = ("nfpa2001-halocarbon-design", "nfpa2001-tee-factor", "nfpa2001-altitude")


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(norm):
    return (norm.mapping("nfpa2001-halocarbon-design", "design"),
            {r["tees"]: r["factor"] for r in norm.rows("nfpa2001-tee-factor", "tees")},
            [(r["altitude_km"] * 1000, r["factor"]) for r in norm.rows("nfpa2001-altitude", "altitude")])


class CleanAgentModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        design, tees, altitudes = norm_inputs(norm)
        altitude_table = [(km / 1000, f) for km, f in altitudes]
        rows = [domain.enclosure(p.agent, e, design, tees, altitude_table) for e in p.enclosures]
        return dict(rows=rows, design=design, sources=[norm.source(t) for t in TABLES])

    def outputs(self, p, r):
        return [Output("clean_agent.quantities", {x["id"]: x["weight_kg"] for x in r["rows"]}, "kg", "calculated")]

    def markers(self, p, r):
        w, a, d = words(), p.agent, r["design"]
        lines = [table_row(*w["headers"]), "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for x in r["rows"]:
            lines.append(table_row(x["id"], number(x["volume_m3"], 1), number(x["design_pct"]), number(x["s_min"], 4), number(x["base_kg"], 1),
                                   number(x["tee_factor"]), number(x["altitude_factor"]), number(x["weight_kg"], 1), number(x["max_pct"]),
                                   w["not_occupied"] if not x["occupied"] else (w["complies"] if x["exposure_ok"] else w["fails"])))
        return {"AGENT": a.name, "SOURCE": a.source, "K1": compact(a.k1), "K2": compact(a.k2), "EC_A": number(a.class_a_ec_pct, 1),
                "HEPTANE": number(a.heptane_mec_pct, 1), "EC_B": w["dash"] if a.class_b_ec_pct is None else number(a.class_b_ec_pct, 1),
                "NOAEL": number(a.noael_pct, 1), "SF_AUTO": number(d["safety_factor_class_a_automatic"], 1),
                "SF_MANUAL": number(d["safety_factor_class_a_manual"], 1), "SF_B": number(d["safety_factor_class_b"], 1),
                "RETENTION": number(d["retention_fraction"] * 100, 0), "RETENTION_MIN": number(d["retention_min"], 0),
                "TABLE": "\n".join(lines), "TOTAL": number(sum(x["weight_kg"] for x in r["rows"]), 1),
                "LARGEST": number(max(x["weight_kg"] for x in r["rows"]), 1),
                "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    def serialize(self, p, r):
        return {k: v for k, v in r.items() if k != "sources"}

    def blockers(self, p, r):
        w = words()
        return [f"{x['id']}: {w['exposure_blocker']}" for x in r["rows"] if not x["exposure_ok"]]
