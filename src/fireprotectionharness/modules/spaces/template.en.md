# Introduction

This memo describes the spaces of the building that the fire detection design covers: their size, ceiling, environment and detection zone. It calculates nothing: it validates the model declared by the project and publishes it for the detector layout and the cause-and-effect study.

# Design data

The building has @@SPACE_COUNT@@ space(s) on @@FLOOR_COUNT@@ floor(s), with a total rectangular floor area of @@TOTAL_AREA@@ m².

@@SPACE_TABLE@@

# General calculation methodology

Each space is a rectangle with a flat record: floor, identifier, dimensions, ceiling height and type, environment tags and zone. The environment tags and the ceiling type decide the detector technology and whether a space can be laid out by this harness. Polygonal rooms, voids above and below the ceiling and escape routes are not modelled.

# Calculation

The floor area of each space is its length times its width; the total is the sum of the spaces.

# Results

@@FLOOR_TABLE@@

# Conclusions

The spaces are the common basis of the detector layout and of the zones used by the cause-and-effect study. A change here requires recalculating both.

# References

- Building description supplied by the project.

# Annexes

## Annex A - Input data

The input data are those of the design data section.
