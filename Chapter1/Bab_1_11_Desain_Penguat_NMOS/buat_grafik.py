"""Bangun ulang gambar dari keluaran ngspice. Memerlukan Matplotlib dan NumPy."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIG = ROOT / "gambar"
FIG.mkdir(exist_ok=True)
TEAL, NAVY, ORANGE, GREY = "#007e7a", "#142b46", "#b94f1f", "#52657a"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.labelcolor": NAVY, "text.color": NAVY, "axes.edgecolor": "#bac6d2",
                     "grid.color": "#dde6ed", "grid.linewidth": .7, "legend.frameon": False})


def save(fig, name):
    fig.savefig(FIG / (name+".png"), dpi=220, bbox_inches="tight", facecolor="white", pad_inches=.14)
    plt.close(fig)


def schematic():
    fig, ax = plt.subplots(figsize=(8.0,4.4))
    ax.set(xlim=(-.2,8.8), ylim=(-.1,5.05), aspect="equal")
    ax.axis("off")

    def line(xs, ys, color=NAVY):
        ax.plot(xs, ys, color=color, lw=1.8, solid_capstyle="round")

    def ground(x, y):
        line([x,x],[y,y-.18])
        for index, width in enumerate((.35,.24,.12)):
            yy=y-.18-.085*index
            line([x-width/2,x+width/2],[yy,yy])

    def mark(x,y,color=NAVY):
        ax.plot(x,y,"o",color=color,ms=4)

    def label(x,y,value, **kwargs):
        ax.text(x,y,value,fontsize=10,va="center", **kwargs)

    ax.add_patch(Circle((.8,1.82),.34,fill=False,color=NAVY,lw=1.8))
    tt=np.linspace(0,2*np.pi,80)
    line(.8+(tt/np.pi-1)*.23,1.82+.11*np.sin(tt),TEAL)
    line([.8,.8,3.23],[2.16,3.13,3.13])
    line([.8,.8],[1.48,.95])
    ground(.8,.95)
    mark(2.02,3.13,TEAL)
    label(2.02,3.40,"in  (gate)",ha="center",color=TEAL)
    label(.1,1.16,"VIN",ha="left")
    label(1.27,1.82,"0,60 V DC + sinus")
    label(1.27,1.50,"10 mV puncak, 100 kHz",color=GREY)

    line([3.23,3.23],[2.82,3.44])
    line([3.40,3.40],[2.78,3.48])
    line([3.40,4.00,4.00],[3.44,3.44,3.72])
    line([3.40,4.00,4.00],[2.82,2.82,.95])
    ground(4,.95)
    line([3.42,4.30,4.30,4.00],[3.13,3.13,2.58,2.58])
    ax.annotate("", xy=(3.43,3.13), xytext=(3.93,3.13),
                arrowprops={"arrowstyle":"-|>","color":NAVY,"lw":1.4})
    mark(4,2.58)
    label(4.46,2.92,"M1  NMOS")
    label(4.46,2.57,"S dan bulk ke ground",color=GREY)
    label(4.46,2.22,"W/L = 42 µm / 1 µm",color=GREY)
    label(3.72,3.64,"D",ha="right")

    line([6,6],[4.08,3.92])
    ys=np.linspace(4.08,4.63,9)
    line([6,5.89,6.11,5.89,6.11,5.89,6.11,5.89,6],ys)
    line([6,6],[4.63,4.80])
    label(6,4.98,"VDD = 1,8 V",ha="center")
    label(6.28,4.38,"RL = 20 kΩ")
    line([4,6,7.28],[3.72,3.72,3.72],TEAL)
    line([6,6],[3.72,3.92])
    mark(6,3.72,TEAL)
    label(6,3.43,"out",ha="center",color=TEAL)
    line([7.28,7.28],[3.72,2.53])
    line([7.02,7.54],[2.53,2.53])
    line([7.02,7.54],[2.38,2.38])
    line([7.28,7.28],[2.38,.95])
    ground(7.28,.95)
    label(7.64,2.46,"CL = 2 pF")
    save(fig,"01_skema")


def bode():
    fig, ax = plt.subplots(figsize=(8.2,3.1),layout="constrained")
    for key,name,color,style in (
        ("nominal","Nominal",NAVY,"-"),("f1","F1 · bias turun",ORANGE,"--"),
        ("f2","F2 · CL × 10",TEAL,"-.")):
        freq, gain=np.loadtxt(DATA/f"{key}_ac.dat",skiprows=1).T
        ax.semilogx(freq/1e6,20*np.log10(gain),style,color=color,lw=2,label=name)
    for x,label,color in ((.4775,"0,477 MHz",TEAL),(4.7746,"4,775 MHz",NAVY)):
        ax.axvline(x,color=color,ls=":",alpha=.75)
        ax.annotate(label,(x,1.2), xytext=(6,0),textcoords="offset points",color=color)
    ax.set(xlim=(.01,40),ylim=(-15,27),xlabel="Frekuensi (MHz)", ylabel="Penguatan (dB)")
    ax.grid(True,which="both",alpha=.65)
    ax.legend(loc="lower left",ncol=3)
    save(fig,"02_bode")


def sweep():
    results=json.loads((DATA/"hasil.json").read_text())["cases"]
    cases=[(int(key[3:-2]),value) for key,value in results.items() if key.startswith("f3_")]
    x=[s[0] for s in cases]
    fig,(a,b)=plt.subplots(1,2,figsize=(8.5,3.25),layout="constrained")
    a.plot(x,[s[1]["drain_error_pct"] for s in cases],".-",color=ORANGE,lw=2,label="Galat arus M1")
    a.plot(x,[s[1]["output_error_pct"] for s in cases],"--",color=NAVY,alpha=.75,label="Galat keluaran")
    a.axhline(5,color=GREY,ls=":",label="Ambang 5%")
    a.set(xlim=(9,42),ylim=(0,14),xlabel="Amplitudo masukan (mV puncak)",ylabel="Galat puncak ternormalisasi (%)")
    b.plot(x,[s[1]["min_margin_V"] for s in cases],".-",color=TEAL,lw=2,label="Min. margin saturasi")
    b.plot(x,[s[1]["min_vov_V"] for s in cases],"--",color=NAVY,label="Min. overdrive")
    b.axhline(0,color=GREY,ls=":")
    b.set(xlim=(9,121),xlabel="Amplitudo masukan (mV puncak)",ylabel="Tegangan minimum (V)")
    for ax in (a,b):
        ax.legend(fontsize=8)
        ax.grid()
    save(fig,"03_sweep_f3")


def waveforms():
    fig, axs=plt.subplots(1,3,figsize=(9,3),sharey=True,layout="constrained")
    for ax,amplitude in zip(axs,(10,23,60)):
        time, _, vout, vlin, *_=np.loadtxt(DATA/f"f3_{amplitude:03d}mV_dua_siklus.csv",delimiter=",",skiprows=1).T
        ax.plot((time-time[0])*1e6,vout,color=TEAL,lw=2,label="ngspice")
        ax.plot((time-time[0])*1e6,vlin,"--",color=ORANGE,lw=1.5,label="Linear")
        ax.set(xlabel="Waktu relatif (µs)",title=f"Masukan {amplitude} mV puncak",xticks=[0,5,10,15,20])
        ax.grid()
    axs[0].set_ylabel("Tegangan keluaran (V)")
    axs[-1].legend(fontsize=8,loc="upper right")
    save(fig,"04_transien_f3")


def independent_sweep():
    data = np.genfromtxt(DATA/"sweep_independen.csv", delimiter=",", names=True)
    vg = np.unique(data["VG_V"])
    cl = np.unique(data["CL_pF"])
    shape = (len(cl),len(vg))
    gain = data["gain_VV"].reshape(shape)
    bandwidth = data["fH_MHz"].reshape(shape)
    ok = data["lulus_DC_AC"].reshape(shape)
    fig,(a,b)=plt.subplots(1,2,figsize=(8.8,3.7),layout="constrained")
    a.contourf(vg,cl,ok,levels=(-.5,.5,1.5),colors=("#fae6d8","#c9eae4"))
    g=a.contour(vg,cl,gain,levels=[10],colors=[ORANGE])
    bw=a.contour(vg,cl,bandwidth,levels=[1],colors=[TEAL])
    a.clabel(g,fmt={10:"Gain 10 V/V"},fontsize=8)
    a.clabel(bw,fmt={1:"Bandwidth 1 MHz"},fontsize=8)
    for x,y,name,dx,dy in [(.60,2,"Nominal",4,7),(.54,2,"F1",4,7),(.60,20,"F2",4,-13)]:
        a.scatter(x,y,color=NAVY,s=27,zorder=5,clip_on=False)
        a.annotate(name,(x,y),xytext=(dx,dy),textcoords="offset points",fontsize=8)
    a.set(xlim=(.53,.62),ylim=(2,20),xlabel="Bias gate (V)",ylabel="Kapasitor beban (pF)",
          title="Daerah hijau memenuhi target DC dan AC")
    b.plot(vg,gain[0],color=ORANGE,lw=2,label="Gain · CL = 2 pF")
    b.axhline(10,color=ORANGE,ls=":",alpha=.7)
    b.set(xlabel="Bias gate (V)",ylabel="Penguatan (V/V)",title="Sensitivitas terhadap bias")
    ax=b.twinx()
    ax.plot(vg,bandwidth[0],color=TEAL,lw=2)
    ax.set_ylabel("Bandwidth (MHz)",color=TEAL)
    ax.set_ylim(3.8,5.4)
    ax.spines["right"].set_visible(True)
    b.grid(alpha=.7)
    save(fig,"05_sweep_independen")


def nominal_waveform():
    time, vin, vout, linear, current, *_ = np.loadtxt(
        DATA/"nominal_dua_siklus.csv",delimiter=",",skiprows=1).T
    t=(time-time[0])*1e6
    fig, (a,b) = plt.subplots(2,1,figsize=(8.4,4.2),sharex=True,layout="constrained")
    a.plot(t,(vin-.60)*1000,color=NAVY,label="Masukan relatif terhadap bias")
    a.set_ylabel("Masukan (mV)")
    current_axis=a.twinx()
    current_axis.plot(t,current*1e6,color=ORANGE,ls="--")
    current_axis.set_ylabel("Arus M1 (µA)",color=ORANGE)
    current_axis.spines["right"].set_visible(True)
    b.plot(t,vout,color=TEAL,lw=2,label="Keluaran ngspice")
    b.plot(t,linear,color=NAVY,ls="--",label="Prediksi linear")
    b.set(xlabel="Waktu relatif (µs)",ylabel="Keluaran (V)",xticks=[0,5,10,15,20])
    a.grid()
    b.grid()
    b.legend(ncol=2,loc="lower right",fontsize=8)
    save(fig,"06_transien_nominal")


if __name__ == "__main__":
    schematic()
    bode()
    sweep()
    waveforms()
    independent_sweep()
    nominal_waveform()
