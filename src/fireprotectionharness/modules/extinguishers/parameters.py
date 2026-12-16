"""Design parameters of the extinguishers: hazard and rating for Class A, the floors that differ and the Class B points."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

HAZARDS = ("light", "ordinary", "extra")


@dataclass(frozen=True)
class Parameters:
    hazard: str
    rating_a: int  # the A rating of the extinguisher adopted, e.g. 3 for a 3-A
    source: str
    floors: dict  # floor id -> dict(hazard, max_travel_m) where the project declares it
    class_b: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _hazard(reader, key="hazard"):
    value = _text(reader, key)
    if value not in HAZARDS:
        raise ParameterError(f"{reader._where(key)}: one of {', '.join(HAZARDS)}")
    return value


def _optional(root, key):
    return [] if root.raw(key, None) in (None, []) else root.items(key)


def parse(raw):
    root = ParameterReader(raw, "extinguishers")
    a = root.section("class_a")
    floors = {}
    for f in _optional(root, "floors"):
        travel = f.raw("max_travel_m", None)
        floors[_text(f, "id")] = dict(hazard=_hazard(f) if f.raw("hazard", None) is not None else None,
                                      max_travel_m=None if travel is None else f.number("max_travel_m", minimum=0))
    class_b = tuple(dict(id=_text(b, "id"), hazard=_hazard(b), rating_b=int(b.number("rating_b", minimum=1)),
                         travel_m=b.number("travel_m", minimum=0)) for b in _optional(root, "class_b"))
    return Parameters(_hazard(a), int(a.number("rating_a", minimum=1, maximum=40)), _text(a, "source"), floors, class_b)
