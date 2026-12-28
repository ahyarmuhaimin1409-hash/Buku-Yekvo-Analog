* ---------- Mirror bank v2 (REPAIRED): branch A fed by current-mode distribution ----------
* MPD copies 1/4 of the PMOS mirror current (~5 uA) and sends it as a CURRENT down the long line;
* MLOC (diode, W=2.5u -> same current density as M1) regenerates VBN locally next to the consumer.
MPD  nline vbp vdd vdd PMOS_MODEL W=5u L=1u
RDIST nline vloc 100k
MLOC vloc vloc 0 0 NMOS_MODEL W=2.5u L=1u
CLOC  vloc 0 2p
MA  oa  vloc 0 0 NMOS_MODEL W=10u L=1u
MB  ob  vbn  0 0 NMOS_MODEL W=20u L=1u
MC  oc  vbn  0 0 NMOS_MODEL W=50u L=1u
