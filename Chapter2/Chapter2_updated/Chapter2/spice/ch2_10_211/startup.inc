* ---------- Startup circuit ----------
* MSP: very weak always-on PMOS pull-up of node X (~1-2 uA)
* MSN: senses VBN; when bias is alive it pulls X low
* MSU: when X is high (bias dead) it pulls VBP low -> PMOS mirror turns on
MSP x   0   vdd vdd PMOS_MODEL W=1u  L=100u
MSN x   vbn 0   0   NMOS_MODEL W=10u L=1u
MSU vbp x   0   0   NMOS_MODEL W=2u  L=1u
