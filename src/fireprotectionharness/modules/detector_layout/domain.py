"""Pure detector layout: selection, coverage, grid of detectors, zones, device schedule and quantities.

Everything that is a norm value arrives as an argument (``reference``, read by the module from ``knowledge/standards``)
and so does the selection rule. A coverage rule the research could not obtain is not borrowed from another standard:
the space is reported as not designed, and the project gives the coverage of the detector listing instead.

Layout: a grid of ``nx`` by ``ny`` detectors puts one detector at the centre of each cell of ``dx = L / nx`` by
``dy = W / ny``. The farthest point of a cell from its detector is the half diagonal, which must not pass the coverage
radius, and the cell area must not pass the coverage area when the standard gives one. Among the grids that satisfy
both, the one with the fewest detectors is taken (the squarer one on a tie). Flat, rectangular rooms without
obstructions are assumed.
"""
import math

from fireprotectionharness.core.errors import SelectionError

LIMIT = 200  # detectors per side searched: far above any room
TOLERANCE = 1e-9
DEVICE_CODE = {"smoke": "S", "heat": "H"}
ROUNDING = 4


def coverage_rule(standard, detector, ceiling_height_m, reference, override=None, heat_class="other"):
    """Radius and area one detector may cover, or None when the reference has no value for the combination.

    ``reference`` maps standard -> detector -> entry: ``spacing_m`` and ``max_distance_factor`` (radius = factor x
    spacing, area = spacing squared) or ``radius_m`` (no area), with an optional ``max_ceiling_height_m`` by heat class.
    ``override`` ({radius_m, area_m2}) is the data of the detector listing and replaces the reference.
    """
    if override:
        return dict(standard=standard, detector=detector, radius_m=override["radius_m"], area_m2=override.get("area_m2"),
                    source="override", max_ceiling_height_m=None, height_ok=None)
    entry = reference.get(standard, {}).get(detector)
    if entry is None:
        return None
    if "spacing_m" in entry:
        radius, area = round(entry["max_distance_factor"] * entry["spacing_m"], ROUNDING), round(entry["spacing_m"] ** 2, ROUNDING)
    else:
        radius, area = entry["radius_m"], None
    limits = entry.get("max_ceiling_height_m")
    limit = None if limits is None else limits[heat_class]
    return dict(standard=standard, detector=detector, radius_m=radius, area_m2=area, source="reference",
                max_ceiling_height_m=limit, height_ok=None if limit is None else ceiling_height_m <= limit)


def _fits(dx, dy, radius, area):
    if math.hypot(dx / 2.0, dy / 2.0) > radius + TOLERANCE:
        return False
    return area is None or dx * dy <= area + TOLERANCE


def _smallest_grid(length, width, radius, area):
    """((count, imbalance), nx, ny) of the smallest grid that fits, or None."""
    best = None
    for nx in range(1, LIMIT + 1):
        for ny in range(1, LIMIT + 1):
            dx, dy = length / nx, width / ny
            if not _fits(dx, dy, radius, area):
                continue
            key = (nx * ny, abs(dx - dy))
            if best is None or key < best[0]:
                best = (key, nx, ny)
            break  # more rows only add detectors for this nx
    return best


def room_grid(length_m, width_m, radius_m, area_m2=None):
    """The smallest grid of detectors that satisfies the radius and, when given, the area."""
    best = _smallest_grid(length_m, width_m, radius_m, area_m2)
    if best is None:
        raise SelectionError(f"no grid of at most {LIMIT} detectors per room side satisfies the radius {radius_m:g} m and the area {area_m2} m2")
    _, nx, ny = best
    dx, dy = length_m / nx, width_m / ny
    positions = [[round(dx * (i + 0.5), ROUNDING), round(dy * (j + 0.5), ROUNDING)] for j in range(ny) for i in range(nx)]
    return dict(count=nx * ny, nx=nx, ny=ny, spacing_x_m=round(dx, ROUNDING), spacing_y_m=round(dy, ROUNDING),
                max_distance_m=round(math.hypot(dx / 2.0, dy / 2.0), ROUNDING), cell_area_m2=round(dx * dy, ROUNDING),
                positions=positions)


def max_distance_to_detector(positions, length_m, width_m, step_m=0.25):
    """The largest distance from a point of the room, sampled every ``step_m``, to its nearest detector: an independent check of a layout."""
    worst, y = 0.0, 0.0
    while y <= width_m + TOLERANCE:
        x = 0.0
        while x <= length_m + TOLERANCE:
            worst = max(worst, min(math.hypot(x - px, y - py) for px, py in positions))
            x += step_m
        y += step_m
    return round(worst, ROUNDING)


def not_designed_tags(space, rules):
    """Ceiling type and environment tags of the space that this harness cannot lay out."""
    excluded = rules["not_designed"]
    return [t for t in (space["ceiling_type"],) if t in excluded["ceiling_types"]] + \
           [t for t in space["environment"] if t in excluded["environments"]]


def choose_detector(space, rules):
    """{detector, reason, tags}: given by the designer, forced by the environment, or the default of the rule."""
    if space["detector"]:
        return dict(detector=space["detector"], reason="designer", tags=[])
    heat = [t for t in space["environment"] if t in rules["heat_environments"]]
    if heat:
        return dict(detector="heat", reason="environment", tags=heat)
    return dict(detector=rules["default_detector"], reason="default", tags=[])


def design_space(space, standard, reference, rules):
    """The design of one space, or ``{id, excluded, tags}`` when it cannot be laid out and why."""
    tags = not_designed_tags(space, rules)
    if tags:
        return dict(id=space["id"], excluded="special_space", tags=tags)
    chosen = choose_detector(space, rules)
    rule = coverage_rule(standard, chosen["detector"], space["ceiling_height_m"], reference, space["coverage"], space["heat_class"])
    if rule is None:
        return dict(id=space["id"], excluded="no_coverage", tags=[chosen["detector"]])
    grid = room_grid(space["length_m"], space["width_m"], rule["radius_m"], rule["area_m2"])
    return dict(id=space["id"], floor=space["floor"], name=space["name"], zone=space["zone"], selection=chosen,
                length_m=space["length_m"], width_m=space["width_m"], ceiling_height_m=space["ceiling_height_m"],
                coverage=rule, layout=grid)


def devices(rooms):
    """One record per detector with its tag ``<floor>-<S|H><nnn>`` and its position in the room."""
    out, counters = [], {}
    for room in rooms:
        code = DEVICE_CODE[room["selection"]["detector"]]
        for x, y in room["layout"]["positions"]:
            key = (room["floor"], code)
            counters[key] = counters.get(key, 0) + 1
            out.append(dict(tag=f"{room['floor']}-{code}{counters[key]:03d}", floor=room["floor"], space=room["id"],
                            zone=room["zone"], type=room["selection"]["detector"], x_m=x, y_m=y))
    return out


def zone_areas(rooms):
    """Floor area of each zone, from the spaces that were laid out."""
    areas = {}
    for room in rooms:
        areas[room["zone"]] = areas.get(room["zone"], 0.0) + room["length_m"] * room["width_m"]
    return {zone: round(area, ROUNDING) for zone, area in areas.items()}


def zone_check(areas, max_area_m2):
    """Every zone against the limit the project gives."""
    zones = {zone: dict(area_m2=area, ok=area <= max_area_m2) for zone, area in sorted(areas.items())}
    return dict(max_area_m2=max_area_m2, zones=zones, ok=all(z["ok"] for z in zones.values()))


def zone_schedule(device_list):
    """Devices and spaces of each zone."""
    zones = {}
    for d in device_list:
        row = zones.setdefault(d["zone"], dict(zone=d["zone"], devices=0, spaces=set()))
        row["devices"] += 1
        row["spaces"].add(d["space"])
    return [dict(zone=z["zone"], devices=z["devices"], spaces=sorted(z["spaces"])) for z in sorted(zones.values(), key=lambda v: v["zone"])]


def totals(rooms):
    """Detectors by type and the rooms over the ceiling height limit of their detector."""
    by_type = {}
    for room in rooms:
        kind = room["selection"]["detector"]
        by_type[kind] = by_type.get(kind, 0) + room["layout"]["count"]
    return dict(by_type=by_type, detectors=sum(by_type.values()), rooms=len(rooms),
                over_height=[r["id"] for r in rooms if r["coverage"]["height_ok"] is False])


def bill_of_quantities(by_type):
    """One line per detector type, numbered in alphabetical order of the type."""
    return [dict(item_id=f"FDA-{i:03d}", type=kind, unit="un", quantity=quantity)
            for i, (kind, quantity) in enumerate(sorted(by_type.items()), start=1)]
