"""Hydraulics of the critical path by the density/area method. Pure functions: numbers in, numbers out."""
import math

WATER_BAR_PER_M = 1000 * 9.80665 / 1e5  # pressure of a metre of water column


def friction_bar_per_m(flow_l_min, c, diameter_mm, constant):
    """Hazen-Williams in SI units: constant * Q^1.85 / (C^1.85 * d^4.87)."""
    return constant * flow_l_min ** 1.85 / (c ** 1.85 * diameter_mm ** 4.87)


def remote_sprinkler(density_mm_min, coverage_m2, k_factor, min_pressure_bar):
    """Flow and pressure of the most remote sprinkler: the density over its coverage, never below the minimum pressure."""
    by_density = density_mm_min * coverage_m2
    flow = max(by_density, k_factor * math.sqrt(min_pressure_bar))
    return dict(by_density_l_min=by_density, flow_l_min=flow, pressure_bar=(flow / k_factor) ** 2)


def critical_path(segments, remote, k_factor, c_values, constant):
    """Walk from the most remote sprinkler to the supply: friction and elevation of every segment, and the sprinklers
    at each upstream node discharging at the pressure of that node."""
    flow, pressure, operating, rows = remote["flow_l_min"], remote["pressure_bar"], 1, []
    for s in segments:
        c = c_values[s.pipe]
        per_m = friction_bar_per_m(flow, c, s.diameter_mm, constant)
        friction = per_m * (s.length_m + s.equivalent_length_m)
        elevation = s.rise_m * WATER_BAR_PER_M
        upstream = pressure + friction + elevation
        added = s.sprinklers * k_factor * math.sqrt(upstream)
        velocity = flow / 60000 / (math.pi * (s.diameter_mm / 1000) ** 2 / 4)
        rows.append(dict(id=s.id, flow_l_min=flow, c=c, diameter_mm=s.diameter_mm,
                         length_m=s.length_m + s.equivalent_length_m, friction_bar_per_m=per_m, friction_bar=friction,
                         elevation_bar=elevation, pressure_in_bar=pressure, pressure_out_bar=upstream,
                         velocity_m_s=velocity, sprinklers_added=s.sprinklers))
        flow, pressure, operating = flow + added, upstream, operating + s.sprinklers
    return dict(rows=rows, flow_l_min=flow, pressure_bar=pressure, operating=operating)


def available_pressure(supply, flow_l_min):
    """Pressure of the supply at a flow, from its test: P = Ps - (Ps - Pr) * (Q / Qr)^1.85."""
    return supply.static_bar - (supply.static_bar - supply.residual_bar) * (flow_l_min / supply.flow_l_min) ** 1.85


def run(p, criteria, allowance, c_values, constant, min_pressure_bar):
    density, area = criteria
    required = math.ceil(area / p.coverage_m2 - 1e-9)
    remote = remote_sprinkler(density, p.coverage_m2, p.k_factor, max(min_pressure_bar, p.listed_min_pressure_bar or 0))
    path = critical_path(p.segments, remote, p.k_factor, c_values, constant)
    total_hose, duration = allowance
    demand = path["flow_l_min"] + total_hose
    supply = None
    if p.supply is not None:
        available = available_pressure(p.supply, demand)
        supply = dict(available_bar=available, margin_bar=available - path["pressure_bar"],
                      ok=available >= path["pressure_bar"])
    return dict(density_mm_min=density, area_m2=area, required_sprinklers=required, remote=remote, path=path,
                hose_l_min=total_hose, duration_min=duration, demand_l_min=demand,
                volume_m3=demand * duration / 1000, supply=supply,
                path_complete=path["operating"] >= required)
