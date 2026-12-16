# Introduction

This report determines the flow and pressure the automatic sprinkler system needs at its supply, by the density/area method of NFPA 13, the water reserve for the required duration, and whether the water supply provides them. The calculation walks the critical path from the most remote sprinkler to the supply, segment by segment.

# Design data

Hazard classification: @@HAZARD@@. Design density: @@DENSITY@@ mm/min over an area of @@AREA@@ m². Sprinkler: K factor = @@K_FACTOR@@ L/min/bar^0.5, coverage area @@COVERAGE@@ m² (@@SPRINKLER_SOURCE@@). Inside hose stream: @@INSIDE_HOSE@@ L/min.

# General calculation methodology

Sprinklers of the design area: n = A / A_s, rounded up. Flow of the most remote sprinkler: q = max(D · A_s; K · √p_min), with the minimum operating pressure of the standard or the higher one of the sprinkler listing, and its pressure p = (q / K)².

Friction loss of every segment, with the Hazen-Williams formula in SI units: p_m = 6.05 · 10⁵ · Q^1.85 / (C^1.85 · d^4.87) bar/m, over the length of the segment plus the equivalent length of its fittings. The elevation adds 0.0981 bar per metre. At every upstream node, the operating sprinklers discharge q = K · √p at the pressure of that node.

Water supply: P = P_s − (P_s − P_r) · (Q / Q_r)^1.85, with the static pressure, the residual pressure and the flow of the test.

# Calculation

@@REQUIRED_SPRINKLERS@@ sprinklers are required in the design area. The most remote sprinkler discharges @@REMOTE_FLOW@@ L/min at @@REMOTE_PRESSURE@@ bar (by density, @@BY_DENSITY@@ L/min).

@@PATH_TABLE@@

@@PATH_NOTE@@

# Results

Sprinkler demand at the supply: **@@SPRINKLER_FLOW@@ L/min at @@SPRINKLER_PRESSURE@@ bar**, with @@OPERATING@@ sprinklers operating. With the hose stream of @@HOSE@@ L/min, the total demand is **@@DEMAND@@ L/min** for @@DURATION@@ minutes: a reserve of **@@VOLUME@@ m³**. @@DURATION_CLAUSE@@

@@SUPPLY@@

# Conclusions

A critical path that does not take every sprinkler of the design area, or a supply that does not give the pressure needed, prevents issuing the documents. The values of the standard are pending review until a licensed professional approves them.

# References

@@SOURCES@@

# Annexes

## Annex A - Input data

The hazard classification, the sprinkler, the critical path with its internal diameters, fittings equivalent lengths and elevations, and the test of the water supply are project inputs.
