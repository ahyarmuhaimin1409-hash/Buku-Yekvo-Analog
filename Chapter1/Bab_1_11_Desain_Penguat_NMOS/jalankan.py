"""Simulasi Bab 1.11. Jalankan: python jalankan.py
Memerlukan NumPy, serta executable ngspice atau pustaka libngspice.
"""
import ctypes as ct
from ctypes.util import find_library
import json
import math
from pathlib import Path
import shutil
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data"
F_SIGNAL = 100_000
CASES = {"nominal": (.60, 10, 2), "f1": (.54, 10, 2),
         "pulih_f1": (.60, 10, 2), "f2": (.60, 10, 20),
         "pulih_f2": (.60, 10, 2)}
AMPLITUDES = (10, 11, 12, 13, 14, 15, 16, 20, 21, 22, 23, 24, 25, 28, 29, 30, 38, 39, 40, 60, 100, 120)
CASES.update({f"f3_{a:03d}mV": (.60, a, 2) for a in AMPLITUDES})
CASES["pulih_f3"] = (.60, 10, 2)


def circuit(bias=.60, amplitude=10, cap=2):
    return f"""* Bab 1.11 - common-source NMOS, model pengajaran
.param VG={bias} AMP={amplitude}m CLOAD={cap}p
VDD vdd 0 1.8
VIN in 0 DC {{VG}} AC 1 SIN({{VG}} {{AMP}} 100k)
RL vdd out 20k
VID out drain 0
M1 drain in 0 0 MOS_AJAR W=42u L=1u
VIC out cap 0
CL cap 0 {{CLOAD}}
.model MOS_AJAR NMOS (LEVEL=1 VTO=0.5 KP=200u LAMBDA=0.238095238095)
.temp 27
.options reltol=1e-6 abstol=1e-12
"""


def commands(key, include_ac):
    lines = ["set wr_singlescale", "set wr_vecnames", "set numdgt=12", "op",
             "let gm = @m1[gm]", "let gds = @m1[gds]", "let vov = v(in)-0.5",
             "let margin = v(drain)-vov",
             f"wrdata {key}_op.dat v(in) v(out) i(vid) gm gds vov margin"]
    if include_ac:
        lines += ["ac dec 200 1k 100Meg", "let mag_out = mag(v(out)/v(in))",
                  f"wrdata {key}_ac.dat mag_out"]
    lines += ["tran 10n 100u 0 10n", f"wrdata {key}_tran.dat v(in) v(out) i(vid) i(vic)"]
    return lines


class Ngspice:
    def __init__(self):
        self.binary = shutil.which("ngspice")
        if self.binary:
            self.engine = subprocess.check_output([self.binary, "-v"], text=True)
            self.engine = next((s.strip("* ") for s in self.engine.splitlines()
                                if "ngspice-" in s), "ngspice CLI")
            return
        location = find_library("ngspice")
        if not location:
            raise RuntimeError("Pasang ngspice atau libngspice sebelum menjalankan skrip.")
        self.library = ct.CDLL(location)
        self.log = []
        message = ct.CFUNCTYPE(ct.c_int, ct.c_char_p, ct.c_int, ct.c_void_p)
        quit_cb = ct.CFUNCTYPE(ct.c_int, ct.c_int, ct.c_bool, ct.c_bool, ct.c_int, ct.c_void_p)
        self.callbacks = (message(self._receive), message(self._receive), quit_cb(lambda *_: 0))
        self.library.ngSpice_Init.argtypes = [message, message, quit_cb, ct.c_void_p,
                                              ct.c_void_p, ct.c_void_p, ct.c_void_p]
        self.library.ngSpice_Command.argtypes = [ct.c_char_p]
        self.library.ngSpice_Init(*self.callbacks, None, None, None, None)
        self.command("version")
        self.engine = next((line.split("ngspice-", 1)[-1].strip("* ").split()[0]
                            for line in self.log if "ngspice-" in line), "")
        self.engine = f"ngspice-{self.engine} (libngspice)" if self.engine else "ngspice (libngspice)"

    def _receive(self, message, *_):
        self.log.append(message.decode(errors="replace"))
        return 0

    def command(self, command):
        self.library.ngSpice_Command(command.encode())

    def run(self, key, values):
        include_ac = not key.startswith("f3_")
        lines = commands(key, include_ac)
        if self.binary:
            deck = circuit(*values) + ".control\n" + "\n".join(lines) + "\nquit\n.endc\n.end\n"
        else:
            deck = circuit(*values) + ".end\n"
        path = RAW / "simulasi.cir"
        path.write_text(deck, encoding="ascii")
        outputs = [RAW / f"{key}_{analysis}.dat" for analysis in
                   (("op", "ac", "tran") if include_ac else ("op", "tran"))]
        for output in outputs:
            output.unlink(missing_ok=True)
        if self.binary:
            result = subprocess.run([self.binary, "-b", path.name], cwd=RAW,
                                    capture_output=True, text=True, check=True)
            log = result.stdout + result.stderr
        else:
            self.log.clear()
            self.command(f'cd "{RAW}"')
            self.command("source simulasi.cir")
            for line in lines:
                self.command(line)
            log = "\n".join(self.log)
            self.command("destroy all")
        for output in outputs:
            if not output.is_file() or not output.stat().st_size:
                raise RuntimeError(f"Output {output.name} tidak terbentuk.\n{log}")
        return include_ac


def get(key, analysis):
    return np.loadtxt(RAW / f"{key}_{analysis}.dat", skiprows=1, ndmin=2)


def analyze(key, amplitude, with_ac):
    _, gate, out_dc, drain_dc, gm, gds, vov, margin = get(key, "op")[0]
    values = dict(gate_V=gate, out_dc_V=out_dc, drain_uA=drain_dc*1e6, gm_mS=gm*1e3,
                  ro_kohm=1/gds/1e3, overdrive_V=vov, margin_dc_V=margin,
                  upper_rail_margin_V=1.8-out_dc, power_mW=1.8*drain_dc*1e3)
    if with_ac:
        freq, mag = get(key, "ac").T
        target = mag[0]/math.sqrt(2)
        k = np.flatnonzero(mag <= target)[0]
        cutoff = math.exp(np.interp(target, mag[k-1:k+1][::-1], np.log(freq[k-1:k+1][::-1])))
        values.update(gain_VV=mag[0], bandwidth_Hz=cutoff)
    wave = get(key, "tran")
    time = np.linspace(80e-6, 100e-6, 2001)
    vin, vout, current, cap_current = [np.interp(time, wave[:,0], col) for col in wave[:,1:].T]
    capacitance = CASES[key][2]*1e-12
    gm_gain = -gm / (1/20_000 + gds + 2j*np.pi*F_SIGNAL*capacitance)
    linear_vout = out_dc + np.imag(gm_gain * amplitude/1000 * np.exp(2j*np.pi*F_SIGNAL*time))
    linear_id = drain_dc + gm*(vin-gate) + gds*(vout-out_dc)
    drain_error = np.max(np.abs(current-linear_id))/(gm*amplitude/1000)
    output_error = np.max(np.abs(vout-linear_vout))/(abs(gm_gain)*amplitude/1000)
    min_margin = np.min(vout-(vin-.5))
    min_ov = np.min(vin-.5)
    values.update(drain_error_pct=100*drain_error, output_error_pct=100*output_error,
                  min_margin_V=min_margin, min_vov_V=min_ov,
                  out_pp_mV=np.ptp(vout)*1000, cap_peak_uA=np.max(np.abs(cap_current))*1e6)
    np.savetxt(RAW / f"{key}_dua_siklus.csv",
               np.column_stack((time,vin,vout,linear_vout,current,linear_id,cap_current,vout-(vin-.5))),
               delimiter=",", header="time_s,vin_V,vout_V,vout_linear_V,Id_A,Id_linear_A,Icl_A,margin_sat_V",
               comments="")
    return values


def main():
    RAW.mkdir(exist_ok=True)
    (ROOT / "bab1_11.cir").write_text(circuit() + ".op\n* .ac dec 200 1k 100Meg\n* .tran 10n 100u 0 10n\n.end\n",
                                      encoding="ascii")
    engine = Ngspice()
    results = {}
    for key, config in CASES.items():
        with_ac = engine.run(key, config)
        results[key] = analyze(key, config[1], with_ac)
    for key in ("pulih_f1", "pulih_f2", "pulih_f3"):
        for quantity, expected in results["nominal"].items():
            if not math.isclose(results[key][quantity], expected, rel_tol=1e-6, abs_tol=1e-9):
                raise AssertionError(f"Regresi {key} berbeda pada {quantity}")
    (RAW / "simulasi.cir").unlink()
    (RAW / "hasil.json").write_text(json.dumps({"engine": engine.engine, "cases": results}, indent=2)+"\n")
    print(f"{engine.engine}: {len(results)} skenario selesai. Ketiga pengujian ulang cocok dengan nominal.")


if __name__ == "__main__":
    main()
