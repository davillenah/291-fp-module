"""Design parameters of the fire pump: suction, the losses to the system, the pressure rating of the system, the driver
and the pressure maintenance (jockey) pump."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

DRIVERS = ("electric", "diesel")


@dataclass(frozen=True)
class Maintenance:
    normal_leakage_l_min: float  # normal leakage of the system the jockey pump makes up
    min_static_suction_bar: float  # lowest static pressure of the supply at the pump suction
    certified_churn_net_bar: object  # from the certified curve; None until the pump is bought
    source: str


@dataclass(frozen=True)
class Parameters:
    min_suction_bar: float  # lowest suction pressure at the demand flow (tank at its lowest level)
    max_suction_bar: float  # highest static suction pressure, for the shutoff check
    suction_source: str
    discharge_losses_bar: float  # pump room piping and valves up to the base of the system
    serves_inside_hose: bool
    system_rating_bar: float  # lowest pressure rating of the components the pump feeds
    rating_source: str
    driver: str
    maintenance: Maintenance


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _maintenance(r):
    churn = r.raw("certified_churn_net_bar", None)
    if churn is not None:
        churn = r.number("certified_churn_net_bar", minimum=0.1, maximum=40)
    return Maintenance(r.number("normal_leakage_l_min", minimum=0, maximum=500),
                       r.number("min_static_suction_bar", minimum=-0.2, maximum=20), churn, _text(r, "source"))


def parse(raw):
    root = ParameterReader(raw, "fire-pump")
    suction = root.section("suction")
    p_min, p_max = suction.number("min_bar", minimum=-0.2, maximum=20), suction.number("max_bar", minimum=-0.2, maximum=20)
    if p_max < p_min:
        raise ParameterError("fire-pump.suction: max_bar is not lower than min_bar")
    serves = root.raw("serves_inside_hose")
    if not isinstance(serves, bool):
        raise ParameterError("fire-pump.serves_inside_hose: true or false")
    driver = _text(root, "driver")
    if driver not in DRIVERS:
        raise ParameterError(f"fire-pump.driver: one of {', '.join(DRIVERS)}")
    rating = root.section("system_rating")
    return Parameters(p_min, p_max, _text(suction, "source"), root.number("discharge_losses_bar", minimum=0, maximum=10),
                      serves, rating.number("bar", minimum=1, maximum=60), _text(rating, "source"), driver,
                      _maintenance(root.section("pressure_maintenance")))
