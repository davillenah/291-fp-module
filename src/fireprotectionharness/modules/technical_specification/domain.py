"""Listing and design checks of the declared equipment. Pure functions."""


def needs_listing(requirement):
    return not requirement.startswith("approved; listing not required") and requirement != "-"


def design_checks(item, design):
    """Each check: (value name, declared, required, kind of bound, passes)."""
    v, checks = item.values, []

    def check(name, required, bound):
        declared = v.get(name)
        if required is None:
            return
        ok = declared is not None and (declared >= required - 1e-9 if bound == "min" else
                                       declared < required if bound == "below" else abs(declared - required) < 1e-6)
        checks.append(dict(value=name, declared=declared, required=required, bound=bound, ok=ok))

    pump, sprinklers = design.get("pump.selection") or {}, design.get("sprinklers.demand") or {}
    if item.kind == "fire_pump":
        check("rated_l_min", pump.get("rated_l_min"), "min")
        check("rated_bar", pump.get("rated_net_bar"), "min")
    elif item.kind == "jockey_pump":
        check("rated_l_min", pump.get("jockey_min_l_min"), "min")
        if "rated_l_min" in v:
            check("rated_l_min", sprinklers.get("remote_l_min"), "below")
    elif item.kind == "sprinkler":
        check("k_factor", sprinklers.get("k_factor"), "equal")
    elif item.kind == "tank":
        check("capacity_m3", (design.get("supply.reserve") or {}).get("net_required_m3"), "min")
    elif item.kind == "clean_agent_system" and "clean_agent.quantities" in design:
        quantities = design["clean_agent.quantities"]
        if item.enclosure in quantities:
            check("agent_kg", quantities[item.enclosure], "min")
        else:  # the enclosure named is not one of the clean agent report
            checks.append(dict(value="agent_kg", declared=v.get("agent_kg"), required=None, bound="min", ok=False))
    return checks


def run(p, design, listing):
    rows = []
    for item in p.items:
        requirement = listing.get(item.kind)
        if requirement is None:
            rows.append(dict(item=item, known=False, requirement=None, listed_ok=False, checks=[]))
            continue
        listed_ok = bool(item.listing) or not needs_listing(requirement["requirement"])
        rows.append(dict(item=item, known=True, requirement=requirement, listed_ok=listed_ok, checks=design_checks(item, design)))
    failing = [r for r in rows if not r["known"] or not r["listed_ok"] or not all(c["ok"] for c in r["checks"])]
    return dict(rows=rows, failing=[r["item"].tag for r in failing], acceptance=design.get("acceptance.tests"))
