"""Run the teaching models through the ngspice shared library."""
import ctypes as c
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
Path("data").mkdir(exist_ok=True)
spice = c.CDLL("libngspice.so.0")
send_char = c.CFUNCTYPE(c.c_int, c.c_char_p, c.c_int, c.c_void_p)

@send_char
def report(message, _id, _user):
    print(message.decode().removeprefix("stdout ").removeprefix("stderr "))
    return 0

spice.ngSpice_Init(report, None, None, None, None, None, None)
spice.ngSpice_Command.argtypes = [c.c_char_p]
spice.ngSpice_Circ.argtypes = [c.POINTER(c.c_char_p)]

def command(line):
    spice.ngSpice_Command(line.encode())

def load(filename):
    lines = (ROOT / filename).read_text().splitlines()
    deck = (c.c_char_p * (len(lines) + 1))(*(line.encode() for line in lines))
    spice.ngSpice_Circ(deck)

def mirror(label, stem):
    print(f"\n=== {label} ===")
    command("op")
    command("print v(out) v(left) v(tail) @m1[id] @m2[id] @m3[id] @m4[id]")
    command("print @m1[gm] @m2[gm] @m3[gm] @m4[gm] @m1[gds] @m2[gds] @m3[gds] @m4[gds]")
    command("ac dec 100 100 100meg")
    command("meas ac gain FIND vm(out) AT=100")
    command("let threshold = gain/sqrt(2)")
    command("meas ac pole WHEN vm(out)=$&threshold")
    command("set wr_vecnames")
    command("set wr_singlescale")
    command("let gain_v_v = mag(v(out))")
    command("let gain_db = db(v(out))")
    command(f"wrdata data/{stem}_ac.dat gain_v_v gain_db")
    command("dc vdiff -5m 5m 0.05m")
    command("meas dc out_low FIND v(out) AT=-5m")
    command("meas dc out_high MAX v(out)")
    command("let margin_m2 = v(out)-v(inn)+0.45")
    command("let margin_m4 = 1.8-v(out)-(1.8-v(left)-0.45)")
    command("meas dc m2_min MIN margin_m2")
    command("meas dc m4_min MIN margin_m4")
    command(f"wrdata data/{stem}_dc.dat v(out) v(left) v(tail) margin_m2 margin_m4")

def cascode(label):
    print(f"\n=== {label} ===")
    command("op")
    command("print v(x) @mlow[id] @mcas[id] @mlow[gm] @mcas[gm] @mlow[gds] @mcas[gds]")
    command("ac lin 1 100 100")
    command("print 1/mag(vout#branch)")

load("mirror.cir")
mirror("Nominal", "nominal")
command("alter RLOAD 30k")
mirror("5A: RLOAD=30k", "fault_5a")
command("alter RLOAD 300k")
mirror("5A regression", "regresi_5a")
command("alter M4 W=5.1u")
mirror("5C: M4 W +2%", "fault_5c")
command("alter M4 W=5u")
mirror("5C regression", "regresi_5c")
load("cascode.cir")
cascode("Cascode baseline")
command("alter VCAS 0.73")
cascode("5B: VCAS=0.73 V")
command("alter VCAS 0.95")
cascode("5B regression")

load("mirror_error.cir")
for label, voltage, width in (
    ("Matched at equal drain voltages", "1.15", "5u"),
    ("Matched with changed drain voltage", "1.05", "5u"),
    ("Width mismatch at equal drain voltages", "1.15", "5.1u"),
):
    print(f"\n=== {label} ===")
    command(f"alter VOUT {voltage}")
    command(f"alter MOUT W={width}")
    command("op")
    command("print @mref[id] @mout[id]")
