"""Rows of the NFPA 25 summary tables that apply to the project. Pure functions."""

ACTIVITIES = ("inspection", "test", "maintenance")


def applies(row, features):
    return row["applies"] == "all" or row["applies"] in features


def plan(systems, features, grids):
    """One block per installed system, then the valves and trim common to all of them, each sorted by activity."""
    blocks = []
    for system in (*systems, "valves"):
        rows = [r for r in grids[system] if applies(r, features)]
        rows.sort(key=lambda r: ACTIVITIES.index(r["activity"]))
        blocks.append(dict(system=system, rows=rows))
    return blocks


def run(p, pump, grids):
    features = set(p.features)
    if pump is not None and pump.get("driver"):
        features.add(pump["driver"])
    blocks = plan(p.systems, features, grids)
    return dict(blocks=blocks, features=sorted(features), activities=sum(len(b["rows"]) for b in blocks))
