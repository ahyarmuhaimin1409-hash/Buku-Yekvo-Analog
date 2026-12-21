"""Model analitik Bab 1.11. Masukan berupa parameter desain, tanpa membaca data SPICE."""
from pathlib import Path
import json

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
VDD = 1.8
VT = 0.50
BETA = 8.4e-3
LAMBDA = 5/21
RL = 20e3
TARGET_GAIN = 10.0
TARGET_BW = 1e6
TARGET_POWER = 0.5e-3


def saturation(vg, cl):
    """Model DC dan AC orde pertama, dievaluasi hanya pada titik Q saturasi."""
    vov = np.asarray(vg) - VT
    k = BETA * vov**2 / 2
    current = k * (1 + LAMBDA*VDD) / (1 + k*LAMBDA*RL)
    vds = VDD - RL*current
    if np.any(vov <= 0) or np.any(vds < vov):
        raise ValueError("Titik di luar saturasi; kurangi rentang bias.")
    gm = 2*current/vov
    gds = k*LAMBDA
    resistance = 1/(1/RL + gds)
    return dict(vov_V=vov, drain_A=current, out_V=vds, gm_S=gm, ro_ohm=1/gds,
                margin_V=vds-vov, gain_VV=gm*resistance, rout_ohm=resistance,
                tau_s=resistance*cl, bandwidth_Hz=1/(2*np.pi*resistance*cl),
                power_W=VDD*current)


def find_boundary(lo, hi, predicate):
    """Cari perubahan tanda fungsi monoton pada interval yang sudah mengurung akar."""
    sign = np.sign(predicate(lo))
    if sign == np.sign(predicate(hi)):
        raise ValueError("Interval tidak mengurung titik batas.")
    for _ in range(60):
        mid = (lo+hi)/2
        if np.sign(predicate(mid)) == sign:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def main():
    DATA.mkdir(exist_ok=True)
    gate, capacitance = np.meshgrid(np.linspace(.53,.62,91),
                                   np.linspace(2,20,37)*1e-12)
    sweep = saturation(gate,capacitance)
    ok = ((sweep["gain_VV"] >= TARGET_GAIN) & (sweep["bandwidth_Hz"] >= TARGET_BW)
          & (sweep["power_W"] <= TARGET_POWER))
    np.savetxt(DATA/"sweep_independen.csv",
               np.column_stack((gate.ravel(), capacitance.ravel()*1e12,
                                sweep["drain_A"].ravel()*1e6,sweep["gain_VV"].ravel(),
                                sweep["bandwidth_Hz"].ravel()/1e6,sweep["power_W"].ravel()*1e3,
                                sweep["margin_V"].ravel(),ok.ravel().astype(int))),
               delimiter=",",header="VG_V,CL_pF,Id_uA,gain_VV,fH_MHz,Pdc_mW,margin_sat_V,lulus_DC_AC",
               comments="",fmt="%.10g")
    nominal = saturation(.60,2e-12)
    vg_limit = find_boundary(.53,.60,lambda vg: saturation(vg,2e-12)["gain_VV"]-TARGET_GAIN)
    cl_limit = 1/(2*np.pi*nominal["rout_ohm"]*TARGET_BW)
    # Sapuan kuasi-statik selama interval semua titik tetap dalam saturasi.
    angles = np.linspace(0,2*np.pi,4001)
    def waveform_error(amp):
        offset = amp*np.sin(angles)
        nonlinear = saturation(.60+offset,2e-12)["out_V"]
        linear = nominal["out_V"] - nominal["gain_VV"]*offset
        return np.max(np.abs(nonlinear-linear))/(nominal["gain_VV"]*amp)
    amp_limit = find_boundary(.01,.03,lambda amp: waveform_error(amp)-.05)
    # Pada batas saturasi VDS=VOV; cocokkan arus MOS dan arus beban.
    vov_sat = find_boundary(.10,.15,lambda vov:
                            BETA*vov**2/2*(1+LAMBDA*vov)-(VDD-vov)/RL)
    # Skenario input terpisah: aproksimasi Cin efektif, termasuk efek kapasitansi umpan balik bila ada.
    cin = 1e-12
    source_rows = []
    for resistance in (0,10e3,100e3,1e6):
        ratios = [abs(1/(1+2j*np.pi*f*resistance*cin)) for f in (100e3,1e6)]
        source_rows.append((resistance,cin,*ratios))
    np.savetxt(DATA/"sensitivitas_masukan.csv",source_rows,delimiter=",",comments="",
               header="Rs_ohm,Cin_eff_F,mag_Vgate_per_Vsensor_100kHz,mag_Vgate_per_Vsensor_1MHz")
    summary = dict(nominal=nominal,f1=saturation(.54,2e-12),f2=saturation(.60,20e-12),
                   batas_gate_V=vg_limit,batas_CL_pF=cl_limit*1e12,
                   batas_5pct_quasistatic_mV=amp_limit*1000,
                   batas_triode_quasistatic_mV=(vov_sat-.10)*1000,
                   galat_nominal_quasistatic_pct=100*waveform_error(.01))
    (DATA/"model_independen.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(f"{gate.size} kombinasi bias dan beban dievaluasi tanpa data SPICE.")


if __name__ == "__main__":
    main()
