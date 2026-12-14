"""Design parameters of the audibility study: the sounders and the listeners of each area."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Parameters:
    areas: tuple


def area(reader):
    ident = reader.text("id").strip()
    if not ident or "@@" in ident:
        raise ParameterError(f"{reader._where('id')}: write a non-empty text")
    found = dict(id=ident, level_at_1m_db=reader.number("level_at_1m_db", minimum=0),
                 farthest_listener_m=reader.number("farthest_listener_m", minimum=0.001),
                 ambient_db=reader.number("ambient_db", minimum=0), extra_attenuation_db=reader.number("extra_attenuation_db", minimum=0))
    return found


def parse(raw):
    root = ParameterReader(raw, "audibility")
    areas = tuple(area(item) for item in root.items("areas"))
    ids = [a["id"] for a in areas]
    if len(set(ids)) != len(ids):
        raise ParameterError("audibility.areas: an id is used twice")
    return Parameters(areas)
