* ---------- Self-biased beta-multiplier reference (IREF ~ 20 uA) ----------
* M1: diode NMOS W/L=10 (master, sets VBN). M2: K=4x NMOS with RS in source.
* M3/M4: PMOS mirror, M4 diode-connected (VBP).
M1  vbn vbn 0   0   NMOS_MODEL W=10u L=1u
M2  vbp vbn ns  0   NMOS_MODEL W=40u L=1u
RS  ns  0   {RSV}
M3  n3  vbp vdd vdd PMOS_MODEL W=20u L=1u
M4  vbp vbp vdd vdd PMOS_MODEL W=20u L=1u
* 0 V ammeter: measures IREF (current into master diode M1) at every sweep/time point
VM1 n3  vbn 0
* parasitic gate capacitance: VBP couples to VDD, VBN to GND (makes zero state realistic)
CBP vbp vdd 1p
CBN vbn 0   1p
