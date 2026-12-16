"""Design parameters of the standpipe system: the building, the hose valve and the critical path from the most remote outlet."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

ADDS = ("none", "second_outlet", "standpipe")


@dataclass(frozen=True)
class Segment:
    id: str
    length_m: float
    equivalent_length_m: float
    diameter_mm: float
    pipe: str
    rise_m: float
    adds: str  # the flow joining at the upstream node: the second remote outlet or an additional standpipe


@dataclass(frozen=True)
class Parameters:
    sprinklered: bool
    floor_area_m2: float  # largest floor
    hose_valve_loss_bar: float
    valve_source: str
    segments: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _segment(r):
    adds = _text(r, "adds")
    if adds not in ADDS:
        raise ParameterError(f"{r._where('adds')}: one of {', '.join(ADDS)}")
    return Segment(_text(r, "id"), r.number("length_m", minimum=0.01), r.number("equivalent_length_m", minimum=0),
                   r.number("internal_diameter_mm", minimum=20), _text(r, "pipe"), r.number("rise_m", minimum=-300, maximum=300), adds)


def parse(raw):
    root = ParameterReader(raw, "standpipe")
    sprinklered = root.raw("sprinklered")
    if not isinstance(sprinklered, bool):
        raise ParameterError("standpipe.sprinklered: true or false")
    valve = root.section("hose_valve")
    segments = tuple(_segment(s) for s in root.items("critical_path"))
    if not segments:
        raise ParameterError("standpipe.critical_path: at least one segment from the most remote hose connection")
    if sum(s.adds == "second_outlet" for s in segments) != 1:
        raise ParameterError("standpipe.critical_path: exactly one segment adds the second remote outlet")
    return Parameters(sprinklered, root.number("floor_area_m2", minimum=1), valve.number("loss_bar", minimum=0, maximum=3),
                      _text(valve, "source"), segments)
