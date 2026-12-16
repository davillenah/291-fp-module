"""Class I standpipe hydraulics: fixed flows added along the critical path. Pure functions."""
from fireprotectionharness.shared.hydraulics import WATER_BAR_PER_M, friction_bar_per_m, velocity_m_s


def added_flow(kind, standpipes_before, p, rules):
    if kind == "second_outlet":
        return rules["outlet_flow_l_min"]
    if kind == "standpipe":
        large = p.floor_area_m2 > rules["large_floor_area_m2"] and not p.sprinklered
        return rules["second_standpipe_large_unsprinklered_l_min"] if large and standpipes_before == 0 else rules["additional_standpipe_l_min"]
    return 0.0


def run(p, rules, c_values, constant):
    cap = rules["max_flow_sprinklered_l_min" if p.sprinklered else "max_flow_unsprinklered_l_min"]
    flow = rules["outlet_flow_l_min"]
    pressure = rules["min_outlet_pressure_bar"] + p.hose_valve_loss_bar
    rows, standpipes = [], 0
    for s in p.segments:
        c = c_values[s.pipe]
        per_m = friction_bar_per_m(flow, c, s.diameter_mm, constant)
        friction = per_m * (s.length_m + s.equivalent_length_m)
        elevation = s.rise_m * WATER_BAR_PER_M
        out = pressure + friction + elevation
        rows.append(dict(id=s.id, flow_l_min=flow, diameter_mm=s.diameter_mm, c=c, length_m=s.length_m + s.equivalent_length_m,
                         friction_bar_per_m=per_m, friction_bar=friction, elevation_bar=elevation, pressure_out_bar=out,
                         velocity_m_s=velocity_m_s(flow, s.diameter_mm), adds=s.adds))
        add = added_flow(s.adds, standpipes, p, rules)
        standpipes += s.adds == "standpipe"
        flow, pressure = min(flow + add, cap), out
    return dict(rows=rows, flow_l_min=flow, pressure_bar=pressure, cap_l_min=cap, standpipes=1 + standpipes,
                outlet_bar=rules["min_outlet_pressure_bar"])
