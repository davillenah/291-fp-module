# Introduction

This memo selects the detector type of each space, finds the smallest regular grid of detectors that covers it, checks the area of every detection zone and lists the devices and the quantities. The standard, the zone limit and the spaces come from the design basis and the spaces memo.

# Design data

Coverage standard: @@STANDARD@@. Maximum area of a detection zone: @@ZONE_LIMIT@@ m². The coverage values come from: @@NORM_TABLE@@.

# General calculation methodology

Selection: smoke detectors by default; heat detectors where the environment would give false alarms to smoke detectors (cooking, steam, dust, vehicle exhaust, high temperature); a detector given by the designer prevails. Spaces with sloped, beamed or coffered ceilings, hazardous areas, strong air flow or corrosive environments are not laid out: their coverage rules were not obtained and they need a designer.

Layout: a grid of nx by ny detectors puts one detector at the centre of each cell of dx = L / nx by dy = W / ny. The farthest point of a cell from its detector is the half diagonal √((dx/2)² + (dy/2)²), which must not exceed the coverage radius, and the cell area dx · dy must not exceed the coverage area when the standard gives one. Among the grids that satisfy both, the one with the fewest detectors is taken. Each room is assumed flat and rectangular, without obstructions, beams or partitions.

# Calculation

@@ROOM_TABLE@@

# Results

Detectors in total: @@TOTALS@@.

Detection zones:

@@ZONE_TABLE@@

Spaces not designed: @@NOT_DESIGNED@@.

Detector schedule:

@@DEVICE_TABLE@@

Bill of quantities:

@@BOQ_TABLE@@

# Conclusions

Spaces that are not designed, rooms above the ceiling height limit of their detector and zones above the limit prevent issuing the documents. The coverage values and the selection rule are pending review: a person must verify them against the standard before any use.

# References

- Design basis and spaces of the project.
- Norm data of `knowledge/standards`: @@NORM_TABLE@@.

# Annexes

## Annex A - Input data

This memo has no input data of its own.
