"""Test values of every system from the design and the standards. Pure functions."""
import math


def working_pressure(pump, max_static_bar):
    """With a fire pump: its shutoff pressure, which already adds the highest suction; without it: the static supply."""
    return pump["shutoff_bar"] if pump and pump.get("shutoff_bar") is not None else max_static_bar


def sprinkler_test(working_bar, system, rules, air):
    pressure = working_bar + rules["above_working_bar"] if working_bar > rules["working_threshold_bar"] else rules["test_bar"]
    return dict(pressure_bar=pressure, duration_h=rules["duration_h"], air=air if system == "dry" else None)


def greater_test(working_bar, rules):
    """The greater of the fixed test pressure and the working pressure plus the margin."""
    return dict(pressure_bar=max(rules["min_test_bar"], working_bar + rules["above_working_bar"]), duration_h=rules["duration_h"])


def underground(sections, pump_working_bar, static_bar, rules, flushing, allowance):
    rows = []
    for s in sections:
        working = pump_working_bar if s.pumped else static_bar
        test = greater_test(working, rules)
        per_100 = allowance.get(s.nominal_mm)
        makeup = None if per_100 is None else per_100 * s.length_m / 100 * math.sqrt(test["pressure_bar"] / rules["allowance_test_bar"])
        rows.append(dict(id=s.id, nominal_mm=s.nominal_mm, length_m=s.length_m, working_bar=working, flush_l_min=flushing.get(s.nominal_mm),
                         makeup_l_h=makeup, **test))
    return rows


def pump_test(pump, points, controller, suction_flushing, performance):
    rated, net = pump["rated_l_min"], pump["rated_net_bar"]
    limits = {"churn": ("max", performance["max_shutoff_head_ratio"]), "rated": ("min", 1.0),
              "peak": ("min", performance["min_head_ratio_at_overload"])}
    rows = [dict(point=p["point"], flow_l_min=rated * p["flow_ratio"], bound=limits[p["point"]][0],
                 net_bar=net * limits[p["point"]][1]) for p in points]
    flush = suction_flushing.get(pump.get("suction_mm"))
    return dict(rows=rows, controller=dict(controller), electric=pump.get("driver") == "electric",
                suction_flush_l_min=None if flush is None else max(flush, pump["demand_l_min"]))


def run(p, available, norm):
    pump = available.get("pump.selection")
    if pump is not None and pump.get("rated_l_min") is None:
        pump = None
    working = working_pressure(pump, p.max_static_bar)
    result = dict(working_bar=working, pumped=pump is not None)
    if "sprinklers.demand" in available:
        result["sprinklers"] = sprinkler_test(working, p.sprinkler_system, norm["nfpa13"], norm["nfpa13_air"])
    if "standpipe.demand" in available:
        result["standpipes"] = greater_test(working, norm["nfpa14"])
    result["underground"] = underground(p.underground, working, p.max_static_bar, norm["nfpa24"], norm["flushing"], norm["allowance"])
    if pump is not None:
        result["pump"] = pump_test(pump, norm["points"], norm["controller"], norm["suction_flushing"], norm["performance"])
    if "clean_agent.quantities" in available:
        result["clean_agent"] = dict(enclosures=sorted(available["clean_agent.quantities"]), **norm["nfpa2001"])
    if "detectors.totals" in available:
        result["alarm"] = dict(devices=sum(available["detectors.totals"].get("by_type", {}).values()))
    return result
