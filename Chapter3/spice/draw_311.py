# draw_311.py - rangkaian 3 kontrak Tantangan Desain 3.11 dengan arah arus (butuh: pip install schemdraw)
import schemdraw, schemdraw.elements as elm
import matplotlib; matplotlib.use('Agg')
schemdraw.config(fontsize=10)
RED = '#d62728'

def cs_block(d, x0=0):
    """sensor -> RSEN -> CS (M1, RD, RS). return node out"""
    d.add(elm.SourceSin().at((x0, -1.5)).up().label('sensor\n20 mV pk', loc='bottom'))
    d.add(elm.Resistor().right(2.5).label('RSEN 20 kΩ', loc='top'))
    g = d.here
    M = elm.NFet(bulk=False).reverse().anchor('gate').at(g).label('M1 50/1', loc='right')
    d.add(M)
    d.add(elm.Ground().at((x0, -1.5)))
    d.add(elm.Line().at(M.drain).up(0.4)); top = d.here; d.add(elm.Dot())
    d.add(elm.Resistor().up(2.4).label('RD 15 kΩ', loc='bottom')); d.add(elm.Vdd().label('3,3 V'))
    d.add(elm.Label().at((top[0]-1.6, top[1]+1.2)).label('↓ ID = 104 µA', color=RED))
    d.add(elm.Resistor().at(M.source).down(2).label('RS 470 Ω', loc='bottom')); d.add(elm.Ground())
    return top

with schemdraw.Drawing(show=False) as d:
    top = cs_block(d)
    d.add(elm.Line().at(top).right(1.5)); d.add(elm.Dot(open=True).label('vo (gain −10)', loc='right'))
    d.add(elm.Label().at((2, -4.3)).label('Kontrak 1: common-source + degeneration', fontsize=11))
    d.save('fig_311_k1.png', dpi=150)

with schemdraw.Drawing(show=False) as d:
    top = cs_block(d)
    d.add(elm.Line().at(top).right(2.2)); gnode = d.here
    M2 = elm.NFet(bulk=False).reverse().anchor('gate').at(gnode).label('M2 150/1', loc='right')
    d.add(M2)
    d.add(elm.Line().at(M2.drain).up(0.6)); d.add(elm.Vdd().label('3,3 V'))
    d.add(elm.Line().at(M2.source).down(0.5)); s = d.here; d.add(elm.Dot())
    d.add(elm.SourceI().down(2.2).label('MT ≈ 305 µA', loc='top')); d.add(elm.Ground())
    d.add(elm.Label().at((s[0]+0.35, s[1]+0.9)).label('↓ 305 µA', color=RED))
    d.add(elm.Capacitor().at(s).right(2.5).label('CC', loc='top')); d.add(elm.Dot(open=True).label('vL', loc='top'))
    d.add(elm.Resistor().down(2.2).label('RL 5 kΩ', loc='bottom')); d.add(elm.Ground())
    d.add(elm.Label().at((4, -4.3)).label('Kontrak 2: CS → source follower → beban 5 kΩ', fontsize=11))
    d.save('fig_311_k2.png', dpi=150)

with schemdraw.Drawing(show=False) as d:
    M = elm.NFet(bulk=False).label('M1 100/1', loc='left')
    d.add(M)
    d.add(elm.Line().at(M.gate).right(1.2)); d.add(elm.Dot(open=True).label('VBIAS = 1,4 V', loc='right'))
    d.add(elm.Line().at(M.drain).up(0.4)); top = d.here; d.add(elm.Dot())
    d.add(elm.Resistor().up(2.2).label('RD 6,5 kΩ', loc='top')); d.add(elm.Vdd().label('3,3 V'))
    d.add(elm.Label().at((top[0]+1.5, top[1]+1.1)).label('↓ ID ≈ 207 µA', color=RED))
    d.add(elm.Line().at(top).left(1.8)); d.add(elm.Dot(open=True).label('vo', loc='left'))
    d.add(elm.Line().at(M.source).down(0.6)); n = d.here; d.add(elm.Dot().label('node sensor\n(≤ 10 mV)', loc='right'))
    d.add(elm.SourceI().at(n).down(2.2).label('MT ≈ 202 µA', loc='bottom')); d.add(elm.Ground())
    d.add(elm.Line().at(n).left(2.2)); a = d.here
    d.add(elm.SourceI().at(a).down(2.2).reverse().label('sensor\n10 µA pk', loc='top')); d.add(elm.Ground())
    d.add(elm.Line().at(a).left(2.0))
    d.add(elm.Resistor().down(2.2).label('RSI\n100 kΩ', loc='top')); d.add(elm.Ground())
    d.add(elm.Label().at((-1.5, -5.4)).label('Kontrak 3: common-gate (input lewat source)', fontsize=11))
    d.save('fig_311_k3.png', dpi=150)
print('gambar 3.11 dibuat')
