"""Design parameters of the sprinkler hydraulics: hazard, sprinkler, critical path and water supply."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

HAZARDS = ("light", "ordinary_1", "ordinary_2", "extra_1", "extra_2")


@dataclass(frozen=True)
class Segment:
    id: str
    length_m: float
    equivalent_length_m: float  # fittings and valves of the segment, declared by the designer
    diameter_mm: float  # actual internal diameter
    pipe: str  # key of the Hazen-Williams C table
    rise_m: float  # height of the downstream end above the upstream end
    sprinklers: int  # operating sprinklers at the upstream node of the segment


@dataclass(frozen=True)
class Supply:
    static_bar: float
    residual_bar: float
    flow_l_min: float
    source: str


@dataclass(frozen=True)
class Parameters:
    hazard: str
    area_280: bool  # 19.2.3.1.5 requires the 280 m2 design area
    supervised: bool  # waterflow and supervisory devices supervised and monitored: lower duration
    inside_hose_l_min: float
    k_factor: float  # L/min per bar^0.5
    coverage_m2: float
    listed_min_pressure_bar: object  # None unless the listing of the sprinkler asks for more than the standard
    sprinkler_source: str
    segments: tuple
    supply: object  # None while the water supply test is not declared


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _flag(reader, key):
    value = reader.raw(key)
    if not isinstance(value, bool):
        raise ParameterError(f"{reader._where(key)}: true or false")
    return value


def _segment(reader):
    return Segment(_text(reader, "id"), reader.number("length_m", minimum=0.01),
                   reader.number("equivalent_length_m", minimum=0), reader.number("internal_diameter_mm", minimum=5),
                   _text(reader, "pipe"), reader.number("rise_m", minimum=-200, maximum=200),
                   int(reader.number("sprinklers", minimum=0)))


def parse(raw):
    root = ParameterReader(raw, "sprinkler-hydraulics")
    hazard = _text(root, "hazard")
    if hazard not in HAZARDS:
        raise ParameterError(f"sprinkler-hydraulics.hazard: one of {', '.join(HAZARDS)}")
    sprinkler = root.section("sprinkler")
    listed = sprinkler.raw("listed_min_pressure_bar", None)
    segments = tuple(_segment(s) for s in root.items("critical_path"))
    if not segments:
        raise ParameterError("sprinkler-hydraulics.critical_path: at least one segment from the most remote sprinkler")
    supply = None
    if root.raw("supply", None) is not None:
        s = root.section("supply")
        supply = Supply(s.number("static_bar", minimum=0.1), s.number("residual_bar", minimum=0),
                        s.number("flow_l_min", minimum=1), _text(s, "source"))
        if supply.residual_bar >= supply.static_bar:
            raise ParameterError("sprinkler-hydraulics.supply: the residual pressure is lower than the static one")
    return Parameters(hazard, _flag(root, "design_area_280"), _flag(root, "supervised"),
                      root.number("inside_hose_l_min", minimum=0), sprinkler.number("k_factor", minimum=10),
                      sprinkler.number("coverage_m2", minimum=1, maximum=40),
                      None if listed is None else sprinkler.number("listed_min_pressure_bar", minimum=0.1),
                      _text(sprinkler, "source"), segments, supply)
