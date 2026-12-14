"""Pure cause-and-effect matrix of a fire detection system.

The causes are the alarms of every detection zone, the manual call points, the faults and the status inputs of other
systems; the effects are the output interfaces the project lists (notification, HVAC shutdown, smoke dampers, door
release, lift recall, ...). The fire strategy decides all of it: nothing here is a norm value, and no delay or
confirmation is defaulted except ``single``. A phased or staged evacuation cannot be derived from the zones alone: it
needs the sequence of the fire strategy, so it is reported, not guessed. Suppression interfaces are signals only.
"""
from fireprotectionharness.core.errors import ParameterError

PANEL_INDICATION = "panel_indication"
NOTIFICATION_SYSTEMS = ("notification", "voice_evacuation")


def check_zones(interfaces, zones):
    """Every zone an interface names must exist in the building."""
    for item in interfaces:
        unknown = [z for z in item["zones"] if z not in zones]
        if unknown:
            raise ParameterError(f"cause-and-effect.interfaces[{item['id']}].zones: the zone {unknown[0]!r} has no detector in this building")


def is_active(interface, cause):
    """Whether the interface acts on the cause."""
    trigger = interface["trigger"]
    if cause["kind"] == "zone_alarm":
        return trigger == "any_alarm" or (trigger == "zones" and cause["zone"] in interface["zones"])
    if cause["kind"] == "manual_call_point":
        return trigger in ("any_alarm", "manual")
    return cause["kind"] == "fault" and trigger == "fault"


def causes(zones, interfaces):
    found = [dict(id=f"alarm/{z}", kind="zone_alarm", zone=z) for z in zones]
    found += [dict(id="manual_call_point", kind="manual_call_point"), dict(id="fault", kind="fault")]
    return found + [dict(id=f"input/{i['id']}", kind="interface_input", interface=i["id"]) for i in interfaces if i["direction"] == "input"]


def effects(outputs):
    found = [dict(id=i["id"], system=i["system"], signal=i["signal"], owner=i["owner"], description=i["description"]) for i in outputs]
    return found + [dict(id=PANEL_INDICATION, system="panel", signal="internal", owner="fire_alarm", description="indication on the panel and the repeaters")]


def cells(cause_list, outputs):
    found = []
    for cause in cause_list:
        found += [dict(cause=cause["id"], effect=i["id"], action="activate", confirmation=i["confirmation"], delay_s=i["delay_s"])
                  for i in outputs if is_active(i, cause)]
        found.append(dict(cause=cause["id"], effect=PANEL_INDICATION, action="indicate", confirmation="single", delay_s=None))
    return found


def sequence_issues(outputs, strategy):
    """Notification interfaces that need the zone sequence of the fire strategy and list none."""
    if strategy == "simultaneous":
        return []
    return [dict(id=i["id"], strategy=strategy) for i in outputs if i["system"] in NOTIFICATION_SYSTEMS and i["trigger"] != "zones"]


def interface_list(interfaces):
    """The interface list with an empty test record per line."""
    return [dict(id=i["id"], system=i["system"], direction=i["direction"], signal=i["signal"], owner=i["owner"], description=i["description"],
                 trigger=i["trigger"], zones=list(i["zones"]), confirmation=i["confirmation"], delay_s=i["delay_s"], test_record="to test at commissioning")
            for i in interfaces]


def build_matrix(zones, interfaces, strategy):
    """{causes, effects, cells, evacuation_strategy} and the issues of the matrix."""
    outputs = [i for i in interfaces if i["direction"] == "output"]
    cause_list = causes(zones, interfaces)
    matrix = dict(causes=cause_list, effects=effects(outputs), cells=cells(cause_list, outputs), evacuation_strategy=strategy)
    return matrix, sequence_issues(outputs, strategy)
