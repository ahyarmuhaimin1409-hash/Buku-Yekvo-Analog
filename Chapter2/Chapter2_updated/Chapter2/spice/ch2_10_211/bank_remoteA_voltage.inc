* ---------- Mirror bank v1: branch A is REMOTE, fed by voltage-mode distribution ----------
* RDIST = RC-filter / long-line resistance between master VBN and A's local gate node
RDIST vbn vloc 100k
CLOC  vloc 0 2p
MA  oa  vloc 0 0 NMOS_MODEL W=10u L=1u
MB  ob  vbn  0 0 NMOS_MODEL W=20u L=1u
MC  oc  vbn  0 0 NMOS_MODEL W=50u L=1u
