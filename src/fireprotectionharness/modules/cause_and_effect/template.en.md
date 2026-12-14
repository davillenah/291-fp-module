# Introduction

This memo builds the cause-and-effect matrix and the interface list of the fire detection system: what each alarm, manual call point and fault triggers, through which interface and under which confirmation logic. The zones come from the detector layout and the evacuation strategy from the design basis; the interfaces and their owners come from the fire strategy of the project.

# Design data

Evacuation strategy: @@STRATEGY@@.

# General calculation methodology

The causes are the alarm of each detection zone, the manual call points, the faults and the status inputs of other systems. The effects are the output interfaces listed by the project and the indication on the panel. An interface acts on a cause according to its trigger: any alarm, the listed zones, the manual call points or the faults. Each interface has a signal type, an owner, a confirmation logic and, when the logic needs a time, the delay given by the fire strategy: no delay is assumed. Suppression interfaces are signals only. A phased or staged evacuation needs the zone sequence of the fire strategy: when a notification interface lists no zones, it is reported and not derived.

# Calculation

The matrix has @@CAUSES@@ cause(s), @@EFFECTS@@ effect(s) and @@CELLS@@ cell(s).

@@MATRIX_TABLE@@

# Results

Interface list, with an empty test record per line:

@@INTERFACE_TABLE@@

Open matters of the evacuation sequence: @@ISSUES@@.

# Conclusions

The matrix must be agreed with the fire engineer, the owners of the interfaces and the authority. An evacuation sequence that is not defined prevents issuing the documents. Every interface is tested at commissioning.

# References

- Fire strategy and list of interfaces supplied by the project.

# Annexes

## Annex A - Input data

The interfaces are those of the project inputs.
