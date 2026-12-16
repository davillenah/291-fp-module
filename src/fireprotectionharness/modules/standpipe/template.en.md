# Introduction

This report calculates the flow and pressure the Class I standpipe system needs at its supply, according to NFPA 14, walking the critical path from the hydraulically most remote 65 mm hose connection.

# Design data

@@SPRINKLERED@@ Area of the largest floor: @@FLOOR_AREA@@ m². Loss in the hose valve: @@VALVE_LOSS@@ bar (@@VALVE_SOURCE@@).

# General calculation methodology

The most remote standpipe delivers @@OUTLET_FLOW@@ L/min through each of its two hydraulically most remote 65 mm hose connections, with at least @@OUTLET_PRESSURE@@ bar residual at the outlet of the most remote one. Each additional standpipe adds @@ADDITIONAL@@ L/min; in a building not sprinklered with floors larger than @@LARGE_AREA@@ m², the second standpipe adds @@SECOND_LARGE@@ L/min. The total flow does not exceed @@CAP@@ L/min.

Friction losses are calculated with the Hazen-Williams formula in SI units, p_m = 6.05 · 10⁵ · Q^1.85 / (C^1.85 · d^4.87) bar/m, over the length of the segment plus the equivalent length of its fittings. The elevation adds 0.0981 bar per metre.

# Calculation

@@TABLE@@

# Results

Demand of the standpipe system at the supply: **@@FLOW@@ L/min at @@PRESSURE@@ bar**, with @@STANDPIPES@@ standpipes in the calculation. In a sprinklered building, the supply is sized for the greater of this demand and the sprinkler demand with its hose streams.

# Conclusions

The water supply and, if needed, the pump must give this flow at this pressure. The values of the standard are pending review until a licensed professional approves them.

# References

@@SOURCES@@

# Annexes

## Annex A - Input data

The critical path with its internal diameters, fittings equivalent lengths and elevations, the loss of the hose valve and the floor area are project inputs.
