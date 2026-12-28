@echo off
REM run_all_ch3.bat - jalankan semua simulasi Bab 3 yang sudah ada
REM Pakai (PowerShell): cd Chapter3\spice  lalu  .\run_all_ch3.bat
set NG=ngspice
set PY=python
echo [1/3] Simulasi NGSpice
for %%f in (dc31_cs dc32_buffer dc32_tran ch3_cs ch3_sf ch3_cg f3a_load f3b_wrong_topology f3c_degen f3c_window f3c_naive_rd k3_bias_drop) do (
  echo    - %%f.cir
  %NG% -b %%f.cir -o %%f_log.txt
)
echo [2/3] Model Python independen (3.9 Sudut Pandang B) + grafik
%PY% model_ch3.py
%PY% plot_ch3.py
echo [3/3] Gambar rangkaian (butuh: pip install schemdraw ; boleh dilewati, gambar sudah ada di zip)
%PY% draw_ch3.py
%PY% draw_311.py
echo.
echo ===== Design Check 3.1 =====
findstr /C:"=====" /C:"real(v(out))" dc31_cs_log.txt
echo ===== Pemeriksaan Desain 3.2 =====
findstr /C:"direct" /C:"at_gate" /C:"at_load" /C:"zout =" dc32_buffer_log.txt
findstr /C:"_pp" /C:"f100_min" dc32_tran_log.txt
echo ===== 3.9 Sudut Pandang C =====
findstr /C:"av " /C:"av_" /C:"zout" /C:"znode" /C:"zt " /C:"_pp" ch3_cs_log.txt ch3_sf_log.txt ch3_cg_log.txt
echo ===== 3.10 =====
findstr /C:"=====" /C:"mag(v(ld))" f3a_load_log.txt
findstr /C:"terminal_pk" /C:"out_pp" f3b_wrong_topology_log.txt
findstr /C:"mag(v(out))" /C:"THD" f3c_degen_log.txt
echo ===== 3.11 Kontrak 3: bias turun =====
findstr /C:"=====" /C:"mag(v(src))" /C:"node_pk" /C:"node_mn" /C:"out_pp" k3_bias_drop_log.txt
pause
