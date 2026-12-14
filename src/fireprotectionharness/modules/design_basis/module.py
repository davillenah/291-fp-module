"""Plugin facade of the design basis: it checks the data and publishes them for every study."""
from dataclasses import asdict
from pathlib import Path

from fireprotectionharness.contracts.envelope import Output
from fireprotectionharness.core import language
from fireprotectionharness.core.formatting import compact
from fireprotectionharness.core.module import Module
from fireprotectionharness.core.storage import read_json
from fireprotectionharness.modules.design_basis import domain, parameters


def words():
    return read_json(Path(__file__).parent / f"words.{language.current()}.json")


class DesignBasisModule(Module):
    def parse(self, raw):
        return parameters.parse(raw)

    def compute(self, p, requirements):
        """Nothing is calculated: the design basis validates what the project declares."""
        return p

    def outputs(self, p, results):
        criteria = dict(zones_max_area_m2=p.zone_max_area_m2, battery=asdict(p.battery),
                        notification=dict(asdict(p.notification), allowable_drop_pct=domain.allowable_drop_pct(
                            p.notification.panel_voltage_v, p.notification.appliance_min_voltage_v)),
                        audibility=asdict(p.audibility))
        return [Output("design.standard", p.standard, "-", "input"),
                Output("design.evacuation_strategy", p.evacuation_strategy, "-", "input"),
                Output("design.criteria", criteria, "-", "input")]

    def markers(self, p, results):
        w, b, n, a = words(), p.battery, p.notification, p.audibility
        who = p.identity
        return {"CLIENT": who.get("client", w["dash"]), "SITE": who.get("site", w["dash"]),
                "LOCALITY": who.get("locality", w["dash"]), "STANDARD": w["standard"][p.standard],
                "EVACUATION_STRATEGY": w["strategy"][p.evacuation_strategy], "ZONE_MAX_AREA": compact(p.zone_max_area_m2),
                "STANDBY_H": compact(b.standby_h), "ALARM_H": compact(b.alarm_h), "AGEING_FACTOR": compact(b.ageing_factor),
                "PANEL_VOLTAGE": compact(n.panel_voltage_v), "APPLIANCE_MIN_VOLTAGE": compact(n.appliance_min_voltage_v),
                "ALLOWABLE_DROP": compact(round(domain.appliance_voltage_gap_v(n.panel_voltage_v, n.appliance_min_voltage_v), 4)),
                "AUDIBLE_MARGIN": compact(a.margin_above_ambient_db),
                "AUDIBLE_MINIMUM": w["none"] if a.minimum_db is None else compact(a.minimum_db)}

    def serialize(self, p, results):
        return dict(identity=p.identity, standard=p.standard, evacuation_strategy=p.evacuation_strategy,
                    zone_max_area_m2=p.zone_max_area_m2, battery=asdict(p.battery), notification=asdict(p.notification),
                    audibility=asdict(p.audibility))
