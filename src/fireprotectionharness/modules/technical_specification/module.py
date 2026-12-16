"""Plugin facade of the technical specification."""
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact, number, table_row
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.knowledge.norm import NormTables
from fireprotectionharness.modules.technical_specification import domain, parameters

LISTING_TABLES = {"nfpa13-listing": "NFPA 13", "nfpa14-listing": "NFPA 14", "nfpa20-listing": "NFPA 20", "nfpa24-listing": "NFPA 24",
                  "nfpa2001-listing": "NFPA 2001", "nfpa72-listing": "NFPA 72"}
TANK = {"requirement": "-", "clause": "4.1", "standard": "NFPA 22"}  # NFPA 22 sets no listing for the tank


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


def norm_inputs(norm):
    listing = {"tank": dict(TANK)}
    for table, standard in LISTING_TABLES.items():
        for row in norm.rows(table, "listing"):
            listing.setdefault(row["kind"], dict(requirement=row["requirement"], clause=row["clause"], standard=standard))
    return listing


class TechnicalSpecificationModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        norm = NormTables.load()
        result = domain.run(p, requirements, norm_inputs(norm))
        result["sources"] = [norm.source(t) for t in LISTING_TABLES]
        return result

    def outputs(self, p, r):
        schedule = [dict(tag=x["item"].tag, kind=x["item"].kind, listing=x["item"].listing,
                         standard=(x["requirement"] or {}).get("standard"), ok=x["item"].tag not in r["failing"]) for x in r["rows"]]
        return [Output("equipment.schedule", schedule, "-", "calculated")]

    def markers(self, p, r):
        w = words()
        lines = [table_row(*w["headers"]), "|---|---|---|---|---|---|---|---|"]
        for x in r["rows"]:
            item, req = x["item"], x["requirement"] or {}
            lines.append(table_row(item.tag, w["kinds"].get(item.kind, item.kind), item.description,
                                   w["requirements"].get(req.get("requirement"), req.get("requirement", "–")),
                                   f"{req['standard']} {req['clause']}" if req else "–", item.listing or "–",
                                   self._values(x, w), self._verdict(x, w)))
        standards = sorted({x["requirement"]["standard"] for x in r["rows"] if x["requirement"]}, key=lambda s: int(s.split()[1]))
        return {"SYSTEMS": ", ".join(dict.fromkeys(w["kinds"].get(x["item"].kind, x["item"].kind) for x in r["rows"])),
                "COUNT": str(len(r["rows"])), "STANDARDS": "\n".join(f"- {s}" for s in standards), "SITE": p.site,
                "TABLE": "\n".join(lines), "TESTS": w["tests_memo" if r["acceptance"] else "tests_general"],
                "WARRANTY": str(p.warranty_months), "VERDICT": w["all_ok"] if not r["failing"] else w["some_fail"].format(tags=", ".join(r["failing"])),
                "SOURCES": "\n".join(f"- {s['title']}, {s['clause']} ({s['status']})" for s in r["sources"])}

    def _values(self, x, w):
        parts = [f"{w['values'][c['value']]} {compact(round(c['declared'], 2)) if c['declared'] is not None else '–'} "
                 f"({w['bounds'][c['bound']]} {number(c['required'], 1)})" for c in x["checks"]]
        return "; ".join(parts) or "–"

    def _verdict(self, x, w):
        if not x["known"]:
            return w["unknown"]
        if not x["listed_ok"]:
            return w["unlisted"]
        return w["ok"] if all(c["ok"] for c in x["checks"]) else w["fails"]

    def serialize(self, p, r):
        rows = [dict(tag=x["item"].tag, kind=x["item"].kind, listing=x["item"].listing, requirement=x["requirement"],
                     listed_ok=x["listed_ok"], checks=x["checks"]) for x in r["rows"]]
        return dict(rows=rows, failing=r["failing"])

    def blockers(self, p, r):
        return [words()["blocker"].format(tag=t) for t in r["failing"]]
