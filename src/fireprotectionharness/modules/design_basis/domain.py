"""Pure checks of the design basis: they say what is inconsistent, never what to design."""


def appliance_voltage_gap_v(panel_voltage_v, appliance_min_voltage_v):
    """Voltage the notification circuits may lose between the panel and the farthest appliance."""
    return panel_voltage_v - appliance_min_voltage_v


def allowable_drop_pct(panel_voltage_v, appliance_min_voltage_v):
    """The same allowance as a percentage of the panel voltage."""
    return 100.0 * appliance_voltage_gap_v(panel_voltage_v, appliance_min_voltage_v) / panel_voltage_v
