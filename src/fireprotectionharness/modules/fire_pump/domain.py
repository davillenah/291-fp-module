"""Fire pump selection. Pure functions."""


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


def run(p, sprinklers, water, capacities, limits):
    flow = sprinklers["flow_l_min"] + (water["inside_hose_l_min"] if p.serves_inside_hose else 0)
    discharge = sprinklers["pressure_bar"] + p.discharge_losses_bar
    net = discharge - p.min_suction_bar
    chosen = select(flow, net, capacities, limits)
    shutoff = None
    if chosen is not None:
        churn = chosen["rated_net_bar"] * limits["max_shutoff_head_ratio"] + p.max_suction_bar
        shutoff = dict(pressure_bar=churn, ok=churn <= p.system_rating_bar)
    return dict(flow_l_min=flow, discharge_bar=discharge, required_net_bar=net, chosen=chosen, shutoff=shutoff)
