# Introduction

This report determines the fire protection water reserve, the net capacity of the tank that keeps it according to NFPA 22, the filling time of the source and the pressure loss of the private fire service main according to NFPA 24, from the demands of the sprinkler and standpipe systems.

# Design data

@@DECLARED@@ (@@TANK_SOURCE@@). Automatic refill during the fire: @@AUTOMATIC@@ L/min; flow of the filling source: @@FILL@@ L/min (@@REFILL_SOURCE@@).

# General calculation methodology

The reserve keeps the greater volume between the sprinkler demand with its hoses, for the duration NFPA 13 sets for its hazard, and the standpipe demand for @@STANDPIPE_DURATION@@ min (NFPA 14).

The net capacity of the tank, plus the automatic refill during that duration, covers the reserve. The net capacity of a suction tank is the volume between the inlet of the overflow and the vortex plate. The filling source refills the needed volume in not more than @@MAX_HOURS@@ h.

The private main is calculated with the Hazen-Williams formula in SI units at the greatest flow of the demands, adding the elevation. When it supplies hydrants, its nominal size is not less than @@MIN_HYDRANT@@ mm.

# Calculation

@@RESERVE_TABLE@@

The demand of @@GOVERNING@@ governs: @@REQUIRED@@ m³ for @@DURATION@@ min. Net capacity needed after the automatic refill: @@NET@@ m³. Smallest standard steel tank size that suffices: @@STANDARD@@ m³.

# Results

@@TANK@@

@@FILL_TEXT@@

@@MAIN@@

# Conclusions

The tank is bought with a net capacity not less than that of this report, measured between the inlet of the overflow and the vortex plate, and the filling source must give the declared flow. The loss of the private main adds to the pressure the systems need. The values of the standard are pending review until a licensed professional approves them.

# References

@@SOURCES@@

# Annexes

## Annex A - Input data

The demands come from the sprinkler and standpipe reports; the tank, the refill, the filling source and the route of the private main are project inputs.
