* bank_noC.inc - sama dengan bank_remoteA_current.inc, tapi MC DIHAPUS (uji falsifikasi)
MPD  nline vbp vdd vdd PMOS_MODEL W=5u L=1u
RDIST nline vloc 100k
MLOC vloc vloc 0 0 NMOS_MODEL W=2.5u L=1u
CLOC  vloc 0 2p
MA  oa  vloc 0 0 NMOS_MODEL W=10u L=1u
MB  ob  vbn  0 0 NMOS_MODEL W=20u L=1u
