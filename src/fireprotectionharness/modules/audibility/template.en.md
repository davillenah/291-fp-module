# Introduction

This memo checks that the alarm sounders reach the required sound level at the farthest listener of each area. The margin above the ambient level and the minimum level come from the design basis; the sounders, the distances and the ambient levels come from the project.

# Design data

Margin above the ambient level: @@MARGIN@@ dB. Minimum level: @@MINIMUM@@ dB.

# General calculation methodology

The level of a sounder falls with the distance by free-field spherical spreading: L(d) = L(1 m) − 20 · log10(d), that is 6 dB per doubling of the distance, plus an extra attenuation given by the project for doors and walls. The required level is the ambient level plus the margin, and not below the minimum level when there is one. The distance for the required level is d = 10^((L(1 m) − required − extra) / 20). Walls, doors and the acoustics of the room are not modelled: the distance is an upper bound for the same level in a real building.

# Calculation

@@AREA_TABLE@@

# Results

The smallest margin of the project is @@WORST@@ dB. Areas that do not comply: @@FAILING@@.

# Conclusions

An area that does not comply prevents issuing the documents until a louder sounder, another sounder position or a measurement on site shows the required level. The required levels are pending review until a person approves them.

# References

- Design basis of the project.
- Sounder data supplied by the project.

# Annexes

## Annex A - Input data

The sounders and listeners are those of the project inputs.
