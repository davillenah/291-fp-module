"""Design parameters of the clean agent: the agent from its listing and the enclosures it protects."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader


@dataclass(frozen=True)
class Agent:
    name: str
    k1: float  # specific volume s = k1 + k2 * t, m3/kg, t in degrees C
    k2: float
    class_a_ec_pct: float  # Class A extinguishing concentration of the listing
    heptane_mec_pct: float  # minimum extinguishing concentration for heptane
    class_b_ec_pct: object  # None when no Class B enclosure is declared
    noael_pct: float  # highest concentration allowed in normally occupied areas without further limits
    source: str


@dataclass(frozen=True)
class Enclosure:
    id: str
    volume_m3: float  # net volume: gross minus the impervious fixed structures
    min_temp_c: float
    max_temp_c: float
    altitude_m: float
    hazard: str  # class_a or class_b
    actuation: str  # automatic or manual
    tees: int  # design factor tee count; 0 for a single hazard or a system that passes a discharge test
    occupied: bool


@dataclass(frozen=True)
class Parameters:
    agent: Agent
    enclosures: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _choice(reader, key, options):
    value = _text(reader, key)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: one of {', '.join(options)}")
    return value


def _flag(reader, key):
    value = reader.raw(key)
    if not isinstance(value, bool):
        raise ParameterError(f"{reader._where(key)}: true or false")
    return value


def _enclosure(r):
    low, high = r.number("min_temp_c", minimum=-40, maximum=80), r.number("max_temp_c", minimum=-40, maximum=80)
    if high < low:
        raise ParameterError(f"{r._where('max_temp_c')}: not lower than min_temp_c")
    return Enclosure(_text(r, "id"), r.number("volume_m3", minimum=0.1), low, high, r.number("altitude_m", minimum=-1000, maximum=3500),
                     _choice(r, "hazard", ("class_a", "class_b")), _choice(r, "actuation", ("automatic", "manual")),
                     int(r.number("tees", minimum=0, maximum=19)), _flag(r, "occupied"))


def parse(raw):
    root = ParameterReader(raw, "clean-agent")
    a = root.section("agent")
    class_b = a.raw("class_b_ec_pct", None)
    agent = Agent(_text(a, "name"), a.number("k1", minimum=0.001), a.number("k2", minimum=0), a.number("class_a_ec_pct", minimum=0.1, maximum=60),
                  a.number("heptane_mec_pct", minimum=0.1, maximum=60), None if class_b is None else a.number("class_b_ec_pct", minimum=0.1, maximum=60),
                  a.number("noael_pct", minimum=0.1, maximum=60), _text(a, "source"))
    enclosures = tuple(_enclosure(e) for e in root.items("enclosures"))
    if not enclosures:
        raise ParameterError("clean-agent.enclosures: at least one protected enclosure")
    if agent.class_b_ec_pct is None and any(e.hazard == "class_b" for e in enclosures):
        raise ParameterError("clean-agent.agent.class_b_ec_pct: needed for a Class B enclosure")
    return Parameters(agent, enclosures)
