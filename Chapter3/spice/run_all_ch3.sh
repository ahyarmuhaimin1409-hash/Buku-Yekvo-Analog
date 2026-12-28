#!/bin/bash
# run_all_ch3.sh - versi Linux/macOS/Git Bash
NG=${NG:-ngspice}; PY=${PY:-python3}
for f in dc31_cs dc32_buffer dc32_tran ch3_cs ch3_sf ch3_cg f3a_load f3b_wrong_topology f3c_degen f3c_window f3c_naive_rd k3_bias_drop; do echo " - $f.cir"; $NG -b $f.cir -o ${f}_log.txt; done
$PY model_ch3.py; $PY plot_ch3.py; $PY draw_311.py; $PY draw_ch3.py || echo "(schemdraw tidak ada, gambar rangkaian dilewati)"
grep -E "=====|real\(v\(out\)\)" dc31_cs_log.txt
grep -E "^direct|^at_|^zout" dc32_buffer_log.txt; grep -E "_pp|f100_min" dc32_tran_log.txt
