# Introduction

This memo sizes the battery of the fire alarm system, checks the voltage drop of the notification circuits and supervises the addressable loops against the limits of the manufacturer. The durations, the ageing factor and the voltages come from the design basis; the loads, the circuits and the loops come from the project.

# Design data

Panel output voltage: @@PANEL_VOLTAGE@@ V. Allowable drop in notification circuits: @@ALLOWABLE_DROP@@ V (@@ALLOWABLE_PCT@@ % of the panel voltage). Ageing and temperature factor of the battery: @@AGEING_FACTOR@@.

# General calculation methodology

Battery: C = (I_standby · T_standby + I_alarm · T_alarm) · k, where k is the ageing and temperature factor, at least 1.

Voltage drop of a circuit: ΔU = I · ρ · 2 · L / S for the go and return conductors, with L the one-way length, ρ the resistivity of copper and S the section. The allowable drop is the difference between the panel voltage and the minimum voltage of the appliance. The maximum length is the one at which the drop reaches that allowance.

Loops: the number of devices, the cable length and the loop resistance are compared with the limits of the manufacturer, which are given by the project.

# Calculation

Notification circuits:

@@CIRCUIT_TABLE@@

Addressable loops:

@@LOOP_TABLE@@

# Results

Standby: @@STANDBY_AH@@ Ah. Alarm: @@ALARM_AH@@ Ah. Battery capacity with the factor: **@@CAPACITY_AH@@ Ah**.

# Conclusions

A circuit or a loop that does not comply prevents issuing the documents until a larger section, a shorter route or another manufacturer limit is adopted. The durations and the factor are pending review until a person approves them.

# References

- Design basis of the project.
- Limits of the manufacturer of the loops, given by the project.

# Annexes

## Annex A - Input data

The loads, circuits and loops are those of the project inputs.
