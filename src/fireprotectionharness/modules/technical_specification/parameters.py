"""Design parameters of the specification: the site, the terms and the equipment declared by the designer."""
from dataclasses import dataclass

from fireprotectionharness.core.errors import ParameterError
from fireprotectionharness.core.parameters import ParameterReader

VALUES = ("rated_l_min", "rated_bar", "k_factor", "capacity_m3", "agent_kg")


@dataclass(frozen=True)
class Item:
    tag: str
    kind: str
    description: str
    listing: str  # laboratory and listing declared, empty when none
    values: dict  # declared design values: rated flow and pressure, K-factor, capacity, agent quantity
    enclosure: str  # for a clean agent system: the enclosure it protects


@dataclass(frozen=True)
class Parameters:
    site: str
    warranty_months: int
    items: tuple


def _text(reader, key):
    value = reader.text(key).strip()
    if not value or "@@" in value:
        raise ParameterError(f"{reader._where(key)}: write a non-empty text")
    return value


def _item(r):
    values = {k: r.number(k, minimum=0) for k in VALUES if r.raw(k, None) is not None}
    listing = r.text("listing", "").strip()
    return Item(_text(r, "tag"), _text(r, "kind"), _text(r, "description"), listing, values, r.text("enclosure", "").strip())


def parse(raw):
    root = ParameterReader(raw, "technical-specification")
    items = tuple(_item(i) for i in root.items("equipment"))
    tags = [i.tag for i in items]
    if len(set(tags)) != len(tags):
        raise ParameterError("technical-specification.equipment: every tag is unique")
    return Parameters(_text(root, "site"), root.integer("warranty_months", minimum=1, maximum=240), items)
