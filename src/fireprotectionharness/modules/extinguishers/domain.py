"""Number of Class A extinguishers per floor and Class B checks. Pure functions."""
import math


def floor_areas(spaces):
    """Floor area of every floor, summed from its spaces, in the order the floors appear."""
    areas = {}
    for s in spaces:
        areas[s["floor"]] = areas.get(s["floor"], 0) + s["length_m"] * s["width_m"]
    return areas


def class_a(area_m2, rating_a, row):
    """Extinguishers of a floor: the area each one protects is its A units times the area per unit, never more than the
    table maximum; at least one per floor."""
    per_extinguisher = min(rating_a * row["area_per_unit_a_m2"], row["max_area_per_extinguisher_m2"])
    count = max(1, math.ceil(area_m2 / per_extinguisher - 1e-9))
    return dict(area_m2=area_m2, per_extinguisher_m2=per_extinguisher, count=count, rating_ok=rating_a >= row["min_rating_a"])


def class_b(point, rows):
    """A Class B point complies when some row of its hazard allows its travel distance with the rating adopted."""
    options = [r for r in rows if r["hazard"] == point["hazard"] and point["travel_m"] <= r["max_travel_m"]]
    needed = min((r["min_rating_b"] for r in options), default=None)
    return dict(point, needed_b=needed, ok=needed is not None and point["rating_b"] >= needed)
