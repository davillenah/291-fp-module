"""Design parameters of the cause-and-effect study: the interfaces the fire strategy defines, each with its owner."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

SYSTEMS = ("notification", "hvac_shutdown", "smoke_damper", "door_release", "lift_recall", "access_control", "pressurisation",
           "smoke_extraction", "bms", "voice_evacuation", "arc_transmission", "suppression_signal", "process_shutdown", "other")
SIGNALS = ("relay", "loop_module", "network", "dry_contact")
DIRECTIONS = ("output", "input")
TRIGGERS = ("any_alarm", "zones", "manual", "fault")
CONFIRMATIONS = ("single", "coincidence", "verification_delay", "investigation")
TIMED = ("verification_delay", "investigation")
DEFAULT_CONFIRMATION = "single"


@dataclass(frozen=True)
class Parameters:
    interfaces: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _choice(reader, key, options, default=None):
    value = reader.text(key) if default is None else reader.text(key, default)
    if value not in options:
        raise ParameterError(f"{reader._where(key)}: use one of {', '.join(options)}")
    return value


def _zones(reader, trigger):
    listed = reader.raw("zones", [])
    if not isinstance(listed, list) or any(not isinstance(z, str) for z in listed):
        raise ParameterError(f"{reader._where('zones')}: use a list of zone names")
    if trigger == "zones" and not listed:
        raise ParameterError(f"{reader._where('zones')}: a trigger by zones needs a non-empty list of zones")
    return tuple(listed)


def _delay(reader, confirmation):
    if confirmation in TIMED:
        return reader.number("delay_s", minimum=0.001)  # from the fire strategy: there is no default
    return None


def interface(reader):
    trigger = _choice(reader, "trigger", TRIGGERS)
    confirmation = _choice(reader, "confirmation", CONFIRMATIONS, DEFAULT_CONFIRMATION)
    return dict(id=_text(reader, "id"), system=_choice(reader, "system", SYSTEMS), direction=_choice(reader, "direction", DIRECTIONS),
                signal=_choice(reader, "signal", SIGNALS), owner=_text(reader, "owner"), description=_text(reader, "description"),
                trigger=trigger, zones=_zones(reader, trigger), confirmation=confirmation, delay_s=_delay(reader, confirmation))


def parse(raw):
    root = ParameterReader(raw, "cause-and-effect")
    listed = root.raw("interfaces")
    if not isinstance(listed, list):
        raise ParameterError("cause-and-effect.interfaces: expected a list")
    found = tuple(interface(item) for item in (root.items("interfaces") if listed else []))
    ids = [i["id"] for i in found]
    if len(set(ids)) != len(ids):
        raise ParameterError("cause-and-effect.interfaces: an id is used twice")
    return Parameters(found)
