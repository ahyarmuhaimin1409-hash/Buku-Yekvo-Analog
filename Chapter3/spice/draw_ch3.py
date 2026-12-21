# draw_ch3.py - gambar rangkaian Bab 3 (butuh: pip install schemdraw)
import schemdraw, schemdraw.elements as elm
import matplotlib; matplotlib.use('Agg')
schemdraw.config(fontsize=11)

def nfet(d, label):
    M = elm.NFet(bulk=False).reverse().label(label, loc='right')
    d.add(M); return M

def cs_stage(fn, title, rl=None):
    with schemdraw.Drawing(show=False) as d:
        M = nfet(d, 'M1')
        d.add(elm.Line().at(M.drain).up(0.5)); top = d.here
        d.add(elm.Dot())
        d.add(elm.Resistor().up().label('RD = 30 kΩ', loc='bottom'))
        d.add(elm.Vdd().label('VDD = 3,3 V'))
        d.add(elm.Line().at(top).right(2)); out = d.here
        d.add(elm.Dot(open=True).label('vo', loc='top'))
        if rl:
            d.add(elm.Line().at(out).right(0.8))
            d.add(elm.Resistor().down(2.5).label(rl, loc='bottom'))
            d.add(elm.Ground())
        d.add(elm.Ground().at(M.source))
        d.add(elm.Line().at(M.gate).left(2))
        d.add(elm.Dot(open=True).label('vi', loc='left'))
        d.add(elm.Label().at((0, -3.0)).label(title, fontsize=11))
        d.save(fn, dpi=150)

def follower(fn):
    with schemdraw.Drawing(show=False) as d:
        M = nfet(d, 'M1 (W/L=166,7)')
        d.add(elm.Line().at(M.drain).up(0.5)); d.add(elm.Vdd().label('VDD = 3,3 V'))
        d.add(elm.Line().at(M.source).down(0.5)); s = d.here
        d.add(elm.Dot())
        d.add(elm.SourceI().down().label('IB = 333 µA', loc='top'))
        d.add(elm.Ground())
        d.add(elm.Capacitor().at(s).right(3.5).label('CC', loc='top')); 
        d.add(elm.Dot(open=True).label('vL', loc='top')); l = d.here
        d.add(elm.Resistor().down().label('RL = 5 kΩ', loc='bottom')); d.add(elm.Ground())
        d.add(elm.Resistor().at(M.gate).left(2.5).label('RS = 20 kΩ', loc='top'))
        d.add(elm.SourceSin().down().label('sensor\nvs', loc='top')); d.add(elm.Ground())
        d.add(elm.Label().at((0, -6.3)).label('Source follower: output diambil dari SOURCE', fontsize=11))
        d.save(fn, dpi=150)

def direct(fn):
    with schemdraw.Drawing(show=False) as d:
        d.add(elm.SourceSin().up().label('sensor vs', loc='bottom'))
        d.add(elm.Resistor().right().label('RS = 20 kΩ', loc='top'))
        d.add(elm.Dot(open=True).label('vL', loc='top'))
        d.add(elm.Resistor().down().label('RL = 5 kΩ', loc='bottom'))
        d.add(elm.Line().left())
        d.add(elm.Ground())
        d.add(elm.Label().at((1.5, -1.3)).label('Disambung langsung', fontsize=11))
        d.save(fn, dpi=150)

cs_stage('fig_dc31_cs.png', 'Common-source (Design Check 3.1)', rl='RL = 20 kΩ')
follower('fig_dc32_follower.png')
direct('fig_dc32_direct.png')
print('gambar rangkaian dibuat')
