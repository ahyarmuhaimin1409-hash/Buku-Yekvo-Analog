@echo off
REM run_all.bat - versi Windows. Pakai: cd Chapter2\spice\ch2_10_211  lalu  run_all.bat
REM Jika "ngspice" membuka jendela GUI, ganti baris di bawah menjadi: set NG=ngspice_con
set NG=ngspice
set PY=python

echo [1/4] Koreksi 2.9 + 2.10A lama
cd ..
%NG% -b supply_fix_29.cir -o supply_fix_29_log.txt
%NG% -b ch2_10a_compliance_fault.cir -o ch2_10a_log.txt
cd ch2_10_211

echo [2/4] Simulasi NGSpice 2.10 + 2.11
for %%f in (dc_op dc_op_v2 f2a_sweep f2a_fault f2a_repaired compl_A compl_B compl_C f2b_voltage f2b_current startup_ok startup_removed startup_v2 startup_v2_removed supply_backbone temp_v2 falsif_noC) do (
  echo    - %%f.cir
  %NG% -b %%f.cir -o %%f_log.txt
)

echo [3/4] Model Python independen
%PY% model_211.py > modelB_log.txt

echo [4/4] Grafik
%PY% plots_211.py
%PY% block.py
%PY% plot_f2a.py
%PY% cek_compliance.py > compliance_hasil.txt
type compliance_hasil.txt
%PY% cek_hasil.py > ringkasan_hasil.txt
type ringkasan_hasil.txt
echo SELESAI. Cek file *_log.txt, *.csv, dan fig_*.png
pause
