"""Design parameters of the power study: the loads, the notification circuits and, when there are any, the loops."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    standby_a: float
    alarm_a: float
    circuits: tuple
    loops: tuple
    resistivity_ohm_mm2_m: object  # None keeps the copper constant of the domain


def _id(reader):
    value = reader.text("id").strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where('id')}: write a non-empty text")
    return value


def circuit(reader):
    return dict(id=_id(reader), current_a=reader.number("current_a", minimum=0), length_m=reader.number("length_m", minimum=0.001),
                section_mm2=reader.number("section_mm2", minimum=0.001))


def loop(reader):
    return dict(id=_id(reader), devices=reader.number("devices", minimum=0), length_m=reader.number("length_m", minimum=0.001),
                resistance_ohm=reader.number("resistance_ohm", minimum=0), max_devices=reader.number("max_devices", minimum=1),
                max_length_m=reader.number("max_length_m", minimum=0.001), max_resistance_ohm=reader.number("max_resistance_ohm", minimum=0.001))


def _items(root, key):
    """The records of an optional list; an empty list means none."""
    if root.raw(key, None) in (None, []):
        return []
    return root.items(key)


def parse(raw):
    root = ParameterReader(raw, "loop-and-battery")
    loads = root.section("loads")
    resistivity = root.raw("resistivity_ohm_mm2_m", None)
    return Parameters(loads.number("standby_a", minimum=0), loads.number("alarm_a", minimum=0),
                      tuple(circuit(c) for c in _items(root, "notification_circuits")), tuple(loop(l) for l in _items(root, "loops")),
                      None if resistivity is None else root.number("resistivity_ohm_mm2_m", minimum=0.0001))
