"""Pure power calculations of a fire alarm system.

Standard circuit formulas. The durations, the ageing factor, the allowed voltage drop and the loop limits are inputs
(the standards and the manufacturer give them). Battery: ``C = (I_standby T_standby + I_alarm T_alarm) k``.
Voltage drop of a two-conductor circuit: ``dU = I rho 2 L / S``, with ``L`` the one-way length.
"""

COPPER_RESISTIVITY_OHM_MM2_M = 0.0175  # copper near 20 C, a physical constant of the material
CONDUCTORS = 2  # go and return
ROUNDING = 4


def battery_capacity_ah(standby_a, standby_h, alarm_a, alarm_h, ageing_factor):
    """Capacity in ampere-hours with its standby and alarm parts."""
    standby, alarm = standby_a * standby_h, alarm_a * alarm_h
    return dict(standby_ah=round(standby, ROUNDING), alarm_ah=round(alarm, ROUNDING),
                capacity_ah=round((standby + alarm) * ageing_factor, ROUNDING), ageing_factor=ageing_factor)


def voltage_drop(current_a, length_m, section_mm2, supply_v, max_drop_pct, resistivity=COPPER_RESISTIVITY_OHM_MM2_M):
    """Drop of a circuit, its percentage of the supply voltage and the check against the limit."""
    drop = current_a * resistivity * CONDUCTORS * length_m / section_mm2
    pct = 100.0 * drop / supply_v
    return dict(drop_v=round(drop, ROUNDING), drop_pct=round(pct, ROUNDING), max_drop_pct=round(max_drop_pct, ROUNDING),
                ok=pct <= max_drop_pct, end_voltage_v=round(supply_v - drop, ROUNDING))


def max_length_m(current_a, section_mm2, supply_v, max_drop_pct, resistivity=COPPER_RESISTIVITY_OHM_MM2_M):
    """The one-way length at which the drop reaches the limit (None for a circuit without load)."""
    if current_a <= 0:
        return None
    return round(max_drop_pct / 100.0 * supply_v * section_mm2 / (current_a * resistivity * CONDUCTORS), 3)


def circuit_check(circuit, supply_v, max_drop_pct, resistivity=COPPER_RESISTIVITY_OHM_MM2_M):
    """The voltage drop of one notification circuit with the length it could reach."""
    result = voltage_drop(circuit["current_a"], circuit["length_m"], circuit["section_mm2"], supply_v, max_drop_pct, resistivity)
    return dict(id=circuit["id"], current_a=circuit["current_a"], length_m=circuit["length_m"], section_mm2=circuit["section_mm2"],
                max_length_m=max_length_m(circuit["current_a"], circuit["section_mm2"], supply_v, max_drop_pct, resistivity), **result)


def loop_check(loop):
    """Devices, cable length and resistance of an addressable loop against the limits of the manufacturer."""
    checks = {name: dict(value=loop[name], limit=loop["max_" + name], ok=loop[name] <= loop["max_" + name])
              for name in ("devices", "length_m", "resistance_ohm")}
    return dict(id=loop["id"], checks=checks, ok=all(c["ok"] for c in checks.values()))
