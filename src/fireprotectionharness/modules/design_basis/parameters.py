"""Design parameters of the design basis. Every value is declared by the project: nothing has a default."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

STANDARDS = ("nfpa72", "bs5839_1")
EVACUATION_STRATEGIES = ("simultaneous", "phased", "staged")
MAX_TEXT = 200


@dataclass(frozen=True)
class Battery:
    standby_h: float
    alarm_h: float
    ageing_factor: float


@dataclass(frozen=True)
class Notification:
    panel_voltage_v: float
    appliance_min_voltage_v: float


@dataclass(frozen=True)
class Audibility:
    margin_above_ambient_db: float
    minimum_db: object  # None when the project gives no minimum level


@dataclass(frozen=True)
class Parameters:
    identity: dict
    standard: str
    evacuation_strategy: str
    zone_max_area_m2: float
    battery: Battery
    notification: Notification
    audibility: Audibility


def _choice(reader, key, options):
    value = reader.text(key)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(options)}")
    return value


def identity(root):
    """The client, site and locality are optional text: the reports show a dash when they are not given."""
    if root.raw("project", None) is None:
        return {}
    reader = root.section("project")
    return {key: reader.text(key) for key in ("client", "site", "locality") if reader.raw(key, None) is not None}


def battery(root):
    reader = root.section("battery")
    return Battery(reader.number("standby_h", minimum=0.001), reader.number("alarm_h", minimum=0.001),
                   reader.number("ageing_factor", minimum=1))


def notification(root):
    reader = root.section("notification")
    found = Notification(reader.number("panel_voltage_v", minimum=1), reader.number("appliance_min_voltage_v", minimum=1))
    if found.appliance_min_voltage_v >= found.panel_voltage_v:
        raise ParameterError("design-basis.notification: the appliance minimum voltage must be below the panel voltage")
    return found


def audibility(root):
    reader = root.section("audibility")
    minimum = reader.raw("minimum_db", None)
    return Audibility(reader.number("margin_above_ambient_db", minimum=0),
                      None if minimum is None else reader.number("minimum_db", minimum=0))


def parse(raw):
    root = ParameterReader(raw, "design-basis")
    return Parameters(identity(root), _choice(root, "standard", STANDARDS),
                      _choice(root, "evacuation_strategy", EVACUATION_STRATEGIES),
                      root.section("zones").number("max_area_m2", minimum=0.001), battery(root), notification(root),
                      audibility(root))
