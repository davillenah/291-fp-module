# Introduction

This report selects the centrifugal fire pump that supplies the sprinkler system according to NFPA 20: its standard capacity and its minimum rated net pressure, from the demand of the sprinkler hydraulic calculation, and checks that the system stands the pressure of the pump at zero flow.

# Design data

Pump demand: @@PUMP_FLOW@@ L/min. @@HOSE_CLAUSE@@ Pressure the sprinklers need at the base of the system: @@SPRINKLER_PRESSURE@@ bar; losses in the pump room up to the base: @@LOSSES@@ bar. Suction pressure: minimum @@MIN_SUCTION@@ bar and maximum @@MAX_SUCTION@@ bar (@@SUCTION_SOURCE@@).

# General calculation methodology

Required net pressure: P_net = P_sprinklers + losses − minimum suction pressure. The greatest demand does not exceed @@MAX_RATIO@@ % of the rated capacity, which is chosen from the table of standard capacities; the rated net pressure is not less than @@MIN_NET@@ bar.

A listed pump delivers at least @@HEAD_OVERLOAD@@ % of its rated pressure at @@OVERLOAD@@ % of its rated flow. A straight line is taken between rated flow and that point, and the minimum rated pressure is the required one divided by the fraction guaranteed at the demand. At zero flow the pressure does not exceed @@SHUTOFF_RATIO@@ % of the rated one, plus the maximum suction.

The minimum sizes of suction, discharge, relief valve and flow meter come from the summary table of centrifugal fire pumps for the adopted capacity. The jockey pump makes up the normal leakage of the system: its flow is not less than that leakage nor @@JOCKEY_MIN@@ L/min and, in an aboveground system only, it is less than the flow of one sprinkler. The jockey stops at the churn pressure plus the lowest static suction, starts @@JOCKEY_STEP@@ bar lower, and the main pump starts @@PUMP_STEP@@ bar below the jockey start.

# Calculation

Pressure at the pump discharge: @@DISCHARGE@@ bar. Required net pressure: @@REQUIRED_NET@@ bar.

@@SELECTION@@

# Results

@@SHUTOFF@@

Driver: @@DRIVER@@. @@ASSEMBLY@@

@@JOCKEY@@ (@@LEAKAGE_SOURCE@@)

# Conclusions

The pump is bought with a rated capacity and a rated net pressure not lower than those of this report, with its curve certified by the manufacturer. The values of the standard are pending review until a licensed professional approves them.

# References

@@SOURCES@@

# Annexes

## Annex A - Input data

The demand comes from the sprinkler hydraulic calculation; the suction, the pump room losses and the pressure rating of the components are project inputs.
