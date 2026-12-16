"""Reserve volume, tank size, filling time and private main hydraulics. Pure functions."""
from fireprotectionharness.shared.hydraulics import WATER_BAR_PER_M, friction_bar_per_m, velocity_m_s


def reserve(water, standpipe, standpipe_duration_min):
    """Volume the reserve keeps: the greater of the sprinkler demand with its hoses and the standpipe demand."""
    rows = [dict(id="sprinklers", flow_l_min=water["flow_l_min"], duration_min=water["duration_min"], volume_m3=water["volume_m3"])]
    if standpipe is not None:
        rows.append(dict(id="standpipes", flow_l_min=standpipe["flow_l_min"], duration_min=standpipe_duration_min,
                         volume_m3=standpipe["flow_l_min"] * standpipe_duration_min / 1000))
    governing = max(rows, key=lambda r: r["volume_m3"])
    return dict(rows=rows, governing=governing)


def tank(required_m3, duration_min, automatic_l_min, declared_m3, standard_sizes):
    """Net capacity needed with the automatic refill counted during the fire, and the capacity adopted."""
    net = max(required_m3 - automatic_l_min * duration_min / 1000, 0)
    standard = next((s for s in sorted(standard_sizes) if s >= net - 1e-9), None)
    adopted = declared_m3 if declared_m3 is not None else standard
    return dict(net_required_m3=net, standard_m3=standard, adopted_m3=adopted,
                ok=adopted is not None and adopted >= net - 1e-9)


def filling(net_required_m3, fill_l_min, max_hours):
    hours = net_required_m3 * 1000 / fill_l_min / 60
    return dict(hours=hours, ok=hours <= max_hours)


def main_hydraulics(m, flow_l_min, c, constant, min_hydrant_mm):
    per_m = friction_bar_per_m(flow_l_min, c, m.diameter_mm, constant)
    friction = per_m * (m.length_m + m.equivalent_length_m)
    elevation = m.rise_m * WATER_BAR_PER_M
    size_ok = not m.supplies_hydrants or m.nominal_mm >= min_hydrant_mm
    return dict(flow_l_min=flow_l_min, c=c, friction_bar_per_m=per_m, friction_bar=friction, elevation_bar=elevation,
                loss_bar=friction + elevation, velocity_m_s=velocity_m_s(flow_l_min, m.diameter_mm), size_ok=size_ok)


def run(p, water, standpipe, norm):
    res = reserve(water, standpipe, norm["standpipe_duration_min"])
    g = res["governing"]
    t = tank(g["volume_m3"], g["duration_min"], p.automatic_refill_l_min, p.net_capacity_m3, norm["standard_sizes"])
    fill = filling(t["net_required_m3"], p.fill_l_min, norm["max_fill_hours"])
    main = None
    if p.main is not None:
        flow = max(r["flow_l_min"] for r in res["rows"])
        main = main_hydraulics(p.main, flow, norm["c_values"][p.main.pipe], norm["hw_constant"], norm["min_hydrant_main_mm"])
    return dict(reserve=res, tank=t, filling=fill, main=main)
