"""Design parameters of the maintenance plan: the systems installed and the features that make a row of NFPA 25 apply."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

SYSTEMS = ("sprinklers", "standpipes", "private_mains", "fire_pump", "water_tank")
FEATURES = ("wet", "dry", "antifreeze", "cooking", "fast_response", "esfr", "extra_high_solder", "harsh", "hose", "electric",
            "diesel", "wood", "unprotected_steel", "other_interior", "supervised_level", "unsupervised_level", "escf", "backflow",
            "unsupervised_valves", "locked_valves", "supervised_valves", "hose_valves", "pressure_reducing")


@dataclass(frozen=True)
class Parameters:
    systems: tuple
    features: tuple


def _choices(reader, key, options):
    values = reader.raw(key)
    if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
        raise ParameterError(f"{reader._where(key)}: a list of texts")
    unknown = sorted(set(values) - set(options))
    if unknown:
        raise ParameterError(f"{reader._where(key)}: {unknown[0]!r} is not one of {', '.join(options)}")
    return tuple(v for v in options if v in values)


def parse(raw):
    root = ParameterReader(raw, "itm-plan")
    systems = _choices(root, "systems", SYSTEMS)
    if not systems:
        raise ParameterError("itm-plan.systems: at least one water-based system")
    return Parameters(systems, _choices(root, "features", FEATURES))
