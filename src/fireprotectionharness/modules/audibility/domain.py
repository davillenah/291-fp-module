"""Pure audibility calculations of alarm sounders.

Free-field spherical spreading: ``L(d) = L(1 m) - 20 log10(d)``, 6 dB per doubling of the distance. Walls, doors and the
room acoustics are not modelled, so the distance is an upper bound for the same level in a real building (an extra
attenuation in dB can be given). The required level comes from the design basis.
"""
import math

REFERENCE_DISTANCE_M = 1.0  # the level of a sounder is given at 1 m, and never extrapolated closer
ROUNDING = 3


def level_at_distance(level_at_1m_db, distance_m, extra_attenuation_db):
    """Sound level at ``distance_m`` (not under 1 m) with an extra attenuation of doors and walls."""
    return round(level_at_1m_db - 20.0 * math.log10(max(distance_m, REFERENCE_DISTANCE_M)) - extra_attenuation_db, ROUNDING)


def distance_for_level(level_at_1m_db, required_db, extra_attenuation_db):
    """Distance at which the level falls to ``required_db``; 0 when the sounder is not loud enough at 1 m."""
    margin = level_at_1m_db - required_db - extra_attenuation_db
    return round(10.0 ** (margin / 20.0), ROUNDING) if margin >= 0 else 0.0


def required_level_db(ambient_db, margin_above_ambient_db, minimum_db):
    """The ambient plus the margin, and not below the minimum when the project gives one."""
    base = ambient_db + margin_above_ambient_db
    return round(base if minimum_db is None else max(base, minimum_db), ROUNDING)


def area_check(area, criteria):
    """Level at the farthest listener of one area against the level required there."""
    required = required_level_db(area["ambient_db"], criteria["margin_above_ambient_db"], criteria["minimum_db"])
    level = level_at_distance(area["level_at_1m_db"], area["farthest_listener_m"], area["extra_attenuation_db"])
    return dict(id=area["id"], ambient_db=area["ambient_db"], required_db=required, level_db=level,
                margin_db=round(level - required, ROUNDING), ok=level >= required,
                max_distance_m=distance_for_level(area["level_at_1m_db"], required, area["extra_attenuation_db"]))
