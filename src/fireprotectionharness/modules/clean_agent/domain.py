"""Halocarbon total flooding. Pure functions."""


def specific_volume(agent, t_c):
    return agent.k1 + agent.k2 * t_c


def design_concentration(agent, enclosure, design):
    """Minimum design concentration: Class A, the greater of the extinguishing concentration times its factor and the
    heptane value; Class B, its extinguishing concentration times the Class B factor."""
    if enclosure.hazard == "class_b":
        return agent.class_b_ec_pct * design["safety_factor_class_b"]
    factor = design["safety_factor_class_a_automatic" if enclosure.actuation == "automatic" else "safety_factor_class_a_manual"]
    return max(agent.class_a_ec_pct * factor, agent.heptane_mec_pct)


def interpolate(points, x):
    points = sorted(points)
    if x <= points[0][0]:
        return points[0][1]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return points[-1][1]


def altitude_factor(altitude_m, table, threshold=0.11):
    """Correction of Table 7.3.3.3, applied only where the pressure differs more than 11 percent from sea level."""
    factor = interpolate(table, altitude_m / 1000)
    return factor if abs(1 - factor) > threshold + 1e-9 else 1.0


def quantity(volume_m3, s, concentration_pct):
    return volume_m3 / s * concentration_pct / (100 - concentration_pct)


def concentration(weight_kg, s, volume_m3):
    return 100 * weight_kg * s / (volume_m3 + weight_kg * s)


def enclosure(agent, e, design, tees, altitudes):
    c = design_concentration(agent, e, design)
    s_min, s_max = specific_volume(agent, e.min_temp_c), specific_volume(agent, e.max_temp_c)
    base = quantity(e.volume_m3, s_min, c)
    tee = tees.get(e.tees, 0.0)
    altitude = altitude_factor(e.altitude_m, altitudes)
    weight = base * (1 + tee) * altitude
    at_max = concentration(weight, s_max, e.volume_m3)
    return dict(id=e.id, volume_m3=e.volume_m3, design_pct=c, s_min=s_min, s_max=s_max, base_kg=base, tee_factor=tee,
                altitude_factor=altitude, weight_kg=weight, max_pct=at_max, occupied=e.occupied,
                exposure_ok=not e.occupied or at_max <= agent.noael_pct)
