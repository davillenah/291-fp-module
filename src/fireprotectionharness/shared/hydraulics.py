"""Common water hydraulics of the suppression memos. Pure functions."""

WATER_BAR_PER_M = 1000 * 9.80665 / 1e5  # pressure of a metre of water column


def friction_bar_per_m(flow_l_min, c, diameter_mm, constant):
    """Hazen-Williams in SI units: constant * Q^1.85 / (C^1.85 * d^4.87), bar per metre."""
    return constant * flow_l_min ** 1.85 / (c ** 1.85 * diameter_mm ** 4.87)


def velocity_m_s(flow_l_min, diameter_mm):
    return flow_l_min / 60000 / (3.141592653589793 * (diameter_mm / 1000) ** 2 / 4)
