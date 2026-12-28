* models_ch3.inc - model MOSFET untuk Bab 3
* NMOS_STD : model Level 1 yang sama dengan Bab 2
.model NMOS_STD NMOS (LEVEL=1 VTO=0.7 KP=100u LAMBDA=0.02)
* NMOS_DC31: lambda disetel supaya pada Q (ID=60uA, VDS=1.5V) gm = 1.5 mS dan ro = 90 kOhm
*            persis seperti soal Design Check 3.1
.model NMOS_DC31 NMOS (LEVEL=1 VTO=0.7 KP=100u LAMBDA=0.25641)
