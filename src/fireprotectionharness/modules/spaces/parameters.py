"""Design parameters of the spaces: floors, rectangular rooms and the facts that decide their detectors."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

CEILING_TYPES = ("flat", "sloped", "beamed", "coffered")
ENVIRONMENTS = ("cooking", "steam", "dust", "vehicle_exhaust", "high_temperature", "smoking", "high_airflow",
                "hazardous_area", "humid", "corrosive")
DETECTORS = ("smoke", "heat")
HEAT_CLASSES = ("A1", "other")


@dataclass(frozen=True)
class Space:
    id: str
    name: str
    use: object
    length_m: float
    width_m: float
    ceiling_height_m: float
    ceiling_type: str
    environment: tuple
    zone: str
    sleeping: bool
    detector: object  # chosen by the designer, or None to let the selection rule decide
    heat_class: str
    coverage: object  # {radius_m, area_m2} of the detector listing, or None


@dataclass(frozen=True)
class Floor:
    id: str
    spaces: tuple


@dataclass(frozen=True)
class Parameters:
    floors: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _choice(reader, key, options, default):
    value = reader.text(key, default)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(options)}")
    return value


def _environment(reader):
    value = reader.raw("environment", [])
    if not isinstance(value, list) or any(tag not in ENVIRONMENTS for tag in value):
        raise ParameterError(f"{reader._where('environment')}: use a list of {', '.join(ENVIRONMENTS)}")
    return tuple(value)


def _detector(reader):
    value = reader.raw("detector", None)
    if value is not None and value not in DETECTORS:
        raise ParameterError(f"{reader._where('detector')}: use one of {', '.join(DETECTORS)}")
    return value


def _coverage(reader):
    if reader.raw("coverage", None) is None:
        return None
    listing = reader.section("coverage")
    area = listing.raw("area_m2", None)
    return {"radius_m": listing.number("radius_m", minimum=0.001),
            "area_m2": None if area is None else listing.number("area_m2", minimum=0.001)}


def _flag(reader, key):
    value = reader.raw(key, False)
    if not isinstance(value, bool):
        raise ParameterError(f"{reader._where(key)}: use true or false")
    return value


def space(reader):
    use = reader.raw("use", None)
    return Space(_text(reader, "id"), _text(reader, "name"), use if use is None else reader.text("use"),
                 reader.number("length_m", minimum=0.001), reader.number("width_m", minimum=0.001),
                 reader.number("ceiling_height_m", minimum=0.001), _choice(reader, "ceiling_type", CEILING_TYPES, "flat"),
                 _environment(reader), reader.text("zone", "Z1"), _flag(reader, "sleeping"), _detector(reader),
                 _choice(reader, "heat_class", HEAT_CLASSES, "other"), _coverage(reader))


def floor(reader, seen_floors):
    ident = _text(reader, "id")
    if ident in seen_floors:
        raise ParameterError(f"{reader._where('id')}: the id {ident!r} is used twice")
    spaces = tuple(space(item) for item in reader.items("spaces"))
    ids = [s.id for s in spaces]
    repeated = sorted({i for i in ids if ids.count(i) > 1})
    if repeated:
        raise ParameterError(f"{reader._where('spaces')}: the id {repeated[0]!r} is used twice")
    return Floor(ident, spaces)


def parse(raw):
    root = ParameterReader(raw, "spaces")
    floors, seen = [], set()
    for item in root.items("floors"):
        floors.append(floor(item, seen))
        seen.add(floors[-1].id)
    return Parameters(tuple(floors))
