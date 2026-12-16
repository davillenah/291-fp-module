"""Fire pump selection, pipe sizes of the pump assembly and pressure maintenance pump. Pure functions."""


def guaranteed_ratio(flow_ratio, overload_ratio, head_at_overload):
    """Least fraction of the rated net pressure a listed pump gives at a fraction of its rated flow: the full rated
    pressure up to rated flow, then a straight line down to the guaranteed head at the overload flow."""
    if flow_ratio <= 1:
        return 1.0
    return 1 - (1 - head_at_overload) * (flow_ratio - 1) / (overload_ratio - 1)


def select(demand_l_min, required_net_bar, capacities, limits):
    """Smallest standard capacity whose overload covers the demand, and the rated net pressure that still gives the
    required pressure at the demand flow."""
    for rated in capacities:
        ratio = demand_l_min / rated
        if ratio <= limits["max_demand_to_rated_flow"]:
            fraction = guaranteed_ratio(ratio, limits["overload_flow_ratio"], limits["min_head_ratio_at_overload"])
            pressure = max(required_net_bar / fraction, limits["min_rated_net_pressure_bar"])
            return dict(rated_l_min=rated, flow_ratio=ratio, head_fraction=fraction, rated_net_bar=pressure)
    return None


def pipe_sizes(rated_l_min, sizes):
    """Minimum nominal sizes of the pump assembly for its rated capacity."""
    return next((dict(s) for s in sizes if s["l_min"] == rated_l_min), None)


def jockey(m, churn_net_bar, one_sprinkler_l_min, rules):
    """Jockey flow window and the pressure settings: stop at churn plus the lowest static suction, start one step below,
    the fire pump one step below the jockey start."""
    flow = max(m.normal_leakage_l_min, rules["min_flow_l_min"])
    stop = churn_net_bar + m.min_static_suction_bar
    start = stop - rules["start_below_stop_bar"]
    return dict(min_flow_l_min=flow, max_flow_l_min=one_sprinkler_l_min,
                flow_ok=one_sprinkler_l_min is None or flow < one_sprinkler_l_min,
                churn_net_bar=churn_net_bar, certified=m.certified_churn_net_bar is not None,
                stop_bar=stop, start_bar=start, pump_start_bar=start - rules["pump_start_below_jockey_bar"])


def run(p, sprinklers, water, capacities, limits, sizes, rules):
    flow = sprinklers["flow_l_min"] + (water["inside_hose_l_min"] if p.serves_inside_hose else 0)
    discharge = sprinklers["pressure_bar"] + p.discharge_losses_bar
    net = discharge - p.min_suction_bar
    chosen = select(flow, net, capacities, limits)
    shutoff = assembly = pressure = None
    if chosen is not None:
        churn = chosen["rated_net_bar"] * limits["max_shutoff_head_ratio"] + p.max_suction_bar
        shutoff = dict(pressure_bar=churn, ok=churn <= p.system_rating_bar)
        assembly = pipe_sizes(chosen["rated_l_min"], sizes)
        churn_net = p.maintenance.certified_churn_net_bar or chosen["rated_net_bar"] * limits["max_shutoff_head_ratio"]
        pressure = jockey(p.maintenance, churn_net, sprinklers.get("remote_l_min"), rules)
    return dict(flow_l_min=flow, discharge_bar=discharge, required_net_bar=net, chosen=chosen, shutoff=shutoff,
                assembly=assembly, jockey=pressure)
