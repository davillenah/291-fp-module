"""Design parameters of the acceptance tests: the supply pressure, the kind of sprinkler system and the underground piping."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

SPRINKLER_SYSTEMS = ("wet", "dry")


@dataclass(frozen=True)
class Section:
    id: str
    nominal_mm: int
    length_m: float
    pumped: bool  # downstream of the fire pump: it sees the pump shutoff pressure


@dataclass(frozen=True)
class Parameters:
    max_static_bar: float  # highest static pressure of the supply at the lowest point of the systems
    static_source: str
    sprinkler_system: str
    underground: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _section(r):
    pumped = r.raw("pumped")
    if not isinstance(pumped, bool):
        raise ParameterError(f"{r._where('pumped')}: true or false")
    return Section(_text(r, "id"), r.integer("nominal_mm", minimum=25, maximum=1000), r.number("length_m", minimum=0.1), pumped)


def parse(raw):
    root = ParameterReader(raw, "acceptance-tests")
    system = _text(root, "sprinkler_system")
    if system not in SPRINKLER_SYSTEMS:
        raise ParameterError(f"acceptance-tests.sprinkler_system: one of {', '.join(SPRINKLER_SYSTEMS)}")
    underground = tuple(_section(s) for s in root.items("underground")) if root.raw("underground", []) else ()
    return Parameters(root.number("max_static_bar", minimum=0, maximum=30), _text(root, "static_source"), system, underground)
