"""Design parameters of the water supply: the tank, its refill and the private fire service main."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Main:
    supplies_hydrants: bool
    nominal_mm: float
    diameter_mm: float  # internal
    length_m: float
    equivalent_length_m: float
    pipe: str
    rise_m: float  # from the supply to the base of the systems


@dataclass(frozen=True)
class Parameters:
    net_capacity_m3: object  # None: the smallest standard size of NFPA 22 is adopted
    tank_source: str
    automatic_refill_l_min: float  # refill that runs during the fire, counted with the net capacity
    fill_l_min: float  # flow of the source that fills the tank
    refill_source: str
    main: object  # Main or None when there is no private main


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _main(r):
    hydrants = r.raw("supplies_hydrants")
    if not isinstance(hydrants, bool):
        raise ParameterError(f"{r._where('supplies_hydrants')}: true or false")
    return Main(hydrants, r.number("nominal_mm", minimum=25, maximum=1000), r.number("internal_diameter_mm", minimum=20, maximum=1000),
                r.number("length_m", minimum=0.1), r.number("equivalent_length_m", minimum=0), _text(r, "pipe"),
                r.number("rise_m", minimum=-300, maximum=300))


def parse(raw):
    root = ParameterReader(raw, "water-supply")
    tank, refill = root.section("tank"), root.section("refill")
    capacity = tank.raw("net_capacity_m3")
    if capacity is not None:
        capacity = tank.number("net_capacity_m3", minimum=0.1)
    automatic = refill.number("automatic_l_min", minimum=0)
    fill = refill.number("fill_l_min", minimum=0.1)
    if automatic > fill:
        raise ParameterError("water-supply.refill: automatic_l_min cannot exceed fill_l_min")
    main = root.raw("private_main", None)
    return Parameters(capacity, _text(tank, "source"), automatic, fill, _text(refill, "source"),
                      None if main is None else _main(root.section("private_main")))
