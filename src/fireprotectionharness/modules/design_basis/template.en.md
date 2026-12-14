# Introduction

This memo sets the design basis of the fire detection and alarm system: the standard, the evacuation strategy and the criteria that the following studies must meet. It calculates nothing: it validates the data declared by the project and makes them available to every memo. The fire strategy, the risk assessment and the requirements of the authority are inputs of the project.

# Design data

## Project

| Item | Value |
|---|---|
| Client | @@CLIENT@@ |
| Site | @@SITE@@ |
| Locality | @@LOCALITY@@ |

## Standard and strategy

| Parameter | Value |
|---|---|
| Detector coverage standard | @@STANDARD@@ |
| Evacuation strategy | @@EVACUATION_STRATEGY@@ |
| Maximum area of a detection zone | @@ZONE_MAX_AREA@@ m² |

## Power supply criteria

| Parameter | Value |
|---|---|
| Standby duration | @@STANDBY_H@@ h |
| Alarm duration | @@ALARM_H@@ h |
| Battery ageing and temperature factor | @@AGEING_FACTOR@@ |
| Panel output voltage | @@PANEL_VOLTAGE@@ V |
| Minimum voltage at the appliance | @@APPLIANCE_MIN_VOLTAGE@@ V |
| Allowable drop in notification circuits | @@ALLOWABLE_DROP@@ V |

## Audibility criteria

| Parameter | Value |
|---|---|
| Margin above the ambient level | @@AUDIBLE_MARGIN@@ dB |
| Minimum level | @@AUDIBLE_MINIMUM@@ dB |

# General calculation methodology

This memo applies no calculation method. Each datum is validated against its type and physical range and published unchanged; the studies of spaces, detectors, power, audibility and cause and effect read it from here and do not repeat it.

# Calculation

There is no calculation: the only check is that the minimum voltage at the appliance is below the panel voltage.

# Results

The standard, the evacuation strategy and the design criteria are published as common bases of the project. They are project data, not results: every later study takes them from here and does not redefine them.

# Conclusions

A change in these data requires recalculating the memos that read them, in the order of their dependencies. The values found by research for the standard are pending review until a person approves them.

# References

- Data supplied by the project.

# Annexes

## Annex A - Input data

The input data are those of the design data section.
