# Chapter 2.10 / 2.11 evidence (NGSpice 42, Level-1 teaching models)

Run any .cir from THIS folder: `ngspice -b <file>.cir`  (they .include models.inc, backbone_core.inc, ...)

| File | Purpose |
|---|---|
| dc_op.cir / dc_op_v2.cir | DC operating point, backbone v1 / v2 (after 2B repair) |
| startup_ok / startup_removed / startup_v2(_removed).cir | Startup transient with / without startup circuit (Failure 2C) |
| f2a_sweep, f2a_fault (RLC 34k), f2a_repaired (16.5k), compl_A/B/C.cir | Failure 2A compliance + per-branch compliance sweeps |
| f2b_voltage.cir / f2b_current.cir | Failure 2B bias-port load, voltage-mode vs current-mode distribution |
| supply_backbone.cir, temp_v2.cir | Supply variation, temperature check |
| model_211.py | View B: independent square-law model (python3 model_211.py) |
| plots_211.py, block.py | Figures |

Note: use 0 V ammeters (e.g. VM1) instead of @device[param] inside .control after a DC sweep;
@device[param] only holds the LAST sweep point (this was the cause of the constant 22.4179 uA IREF in 2.9).

## Menjalankan semuanya sekaligus
- Linux/macOS/Git Bash : `bash run_all.sh`
- Windows (CMD)        : `run_all.bat`  (kalau ngspice membuka GUI, ubah `set NG=ngspice` jadi `set NG=ngspice_con`)
Hasil ringkas tersimpan di `ringkasan_hasil.txt` (dibuat oleh cek_hasil.py).
Python butuh: numpy, scipy, matplotlib  ->  `pip install numpy scipy matplotlib`
