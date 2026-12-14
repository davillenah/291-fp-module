"""Pure model of the spaces: flat records of the rectangular rooms of every floor.

A space is a rectangle (length and width in metres) with its use, ceiling height and type, the environment tags that
decide the detector technology and the zone it belongs to. Polygonal rooms, voids above and below the ceiling and the
escape routes are not in this model.
"""


def space_record(floor_id, space):
    """One flat record: id ``<floor>/<space>`` and every datum of the space."""
    return {"id": f"{floor_id}/{space.id}", "floor": floor_id, "space": space.id, "name": space.name, "use": space.use,
            "length_m": space.length_m, "width_m": space.width_m, "ceiling_height_m": space.ceiling_height_m,
            "ceiling_type": space.ceiling_type, "environment": list(space.environment), "zone": space.zone,
            "sleeping": space.sleeping, "detector": space.detector, "heat_class": space.heat_class,
            "coverage": dict(space.coverage) if space.coverage else None}


def flat_spaces(floors):
    """The spaces of every floor, in order."""
    return [space_record(floor.id, space) for floor in floors for space in floor.spaces]


def floor_area_m2(records):
    """Total rectangular floor area of the spaces."""
    return round(sum(r["length_m"] * r["width_m"] for r in records), 4)


def area_by_floor(records):
    """Floor area of each floor, in the order the floors appear."""
    totals = {}
    for r in records:
        totals[r["floor"]] = totals.get(r["floor"], 0.0) + r["length_m"] * r["width_m"]
    return {floor: round(area, 4) for floor, area in totals.items()}
