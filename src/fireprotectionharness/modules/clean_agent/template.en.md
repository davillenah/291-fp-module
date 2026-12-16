# Introduction

This report calculates the quantity of halocarbon clean agent every enclosure protected by total flooding needs, according to NFPA 2001, and the concentration it reaches at the highest temperature of the enclosure.

# Design data

Agent: @@AGENT@@ (@@SOURCE@@). Specific vapour volume: s = @@K1@@ + @@K2@@ · t m³/kg, with t in °C. Class A extinguishing concentration: @@EC_A@@ %; heptane minimum extinguishing concentration: @@HEPTANE@@ %; Class B extinguishing concentration: @@EC_B@@ %. NOAEL: @@NOAEL@@ %.

# General calculation methodology

Minimum design concentration: for Class A, the greater of the extinguishing concentration times @@SF_AUTO@@ (automatic actuation) or @@SF_MANUAL@@ (manual only) and the heptane value; for Class B, the extinguishing concentration times @@SF_B@@.

Agent quantity: W = V / s · C / (100 − C), with V the net volume, C the design concentration and s the specific volume at the lowest temperature of the enclosure. Where one supply protects several enclosures, the tee factor of the piping is added. Where the ambient pressure differs more than 11 % from sea level, the altitude correction applies. The concentration at the highest temperature is C = 100 · W · s / (V + W · s).

At least @@RETENTION@@ % of the design concentration is held at the highest protected content for @@RETENTION_MIN@@ minutes, checked with the enclosure integrity test.

# Calculation

@@TABLE@@

# Results

Total agent quantity: **@@TOTAL@@ kg**. If one supply protects the enclosures one at a time, the largest one is enough: **@@LARGEST@@ kg**.

# Conclusions

In a normally occupied area, a concentration at the highest temperature above the NOAEL prevents issuing the documents. The values of the standard are pending review until a licensed professional approves them, and the final quantity is set by the flow calculation of the listed system.

# References

@@SOURCES@@

# Annexes

## Annex A - Input data

The constants and concentrations of the agent come from the listing of the agent and the system. The net volumes, the temperatures, the altitude, the actuation and the tee count are project inputs.
