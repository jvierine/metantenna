"""Sweep the 50-ohm RF ports of the SURTR Rev 0 antenna-head X bias tee."""
from pathlib import Path
import argparse
import subprocess
import h5py
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, required=True, help="Directory for simulation outputs")
directory = parser.parse_args().output.resolve()
directory.mkdir(parents=True, exist_ok=True)
# L104 parallel C derived from the BOM's 290 MHz minimum SRF.
# ESR chosen to reproduce approximately Q=35 at 50 MHz.
def simulate(name, parasitics, reverse=False):
    source, load = ('p2', 'p1') if reverse else ('p1', 'p2')
    circuit = f"""SURTR X antenna-head bias tee
Vsrc src 0 AC 2
Rsrc src {source} 50
Rload {load} 0 50
C111 p1 block 1n
C112 supply bypass 100n
L104 p2 coil 1u
"""
    if parasitics:
        circuit += """L111 block b111 .5n
R111 b111 p2 .03
L112 bypass b112 .5n
R112 b112 0 .03
R104 coil supply 9
C104par p2 supply .3012p
C106 p2 0 1p
C105 supply 0 1n
"""
    else:
        circuit += """V111 block p2 0
V112 bypass 0 0
V104 coil supply 0
"""
    # DC_OUT is open to RF for this comparison. Its physical load can be
    # represented by a small-signal admittance at supply through D104.
    circuit += f"""Rref supply 0 1e12
.control
set wr_singlescale
set wr_vecnames
ac lin 2999 100k 150meg
let refl=v({source})-1
let trans=v({load})
wrdata {name}.dat refl trans
quit
.endc
.end
"""
    (directory/f'{name}.cir').write_text(circuit)
    subprocess.run(['ngspice','-b',f'{name}.cir'],cwd=directory,check=True,capture_output=True)
    a=np.loadtxt(directory/f'{name}.dat',skiprows=1)
    return a[:,0], a[:,1]+1j*a[:,2], a[:,3]+1j*a[:,4]

db=lambda x:20*np.log10(np.abs(x))
swr=lambda x:(1+np.abs(x))/(1-np.abs(x))
fig, axes=plt.subplots(2,1,figsize=(8,6.5),sharex=True,layout='constrained')
with h5py.File(directory/'head-biastee.h5','w') as h:
    h.attrs['ports']='Port 1 RF_IN, port 2 RF_OUT_DC_IN, 50 ohms each, DC_OUT RF open'
    for name, parasitics in [('lumped',True),('ideal_LC',False)]:
        f,s11,s21=simulate(name+'-forward',parasitics)
        _,s22,s12=simulate(name+'-reverse',parasitics,True)
        assert np.max(abs(s21-s12))<1e-7
        if not parasitics:
            w=2j*np.pi*f
            z=1/(w*1e-9)
            y=1/(w*1e-6+1/(w*100e-9))
            den=2+z*y+z/50+50*y
            assert np.max(abs(s21-2/den))<1e-7
            assert np.max(abs(s11-(z*y+z/50-50*y)/den))<1e-7
            assert np.max(abs(s22-(-z*y+z/50-50*y)/den))<1e-7
        group=h.create_group(name)
        for key,value in dict(frequency_Hz=f,S11=s11,S21=s21,S12=s12,S22=s22,SWR1=swr(s11),SWR2=swr(s22)).items():
            group[key]=value
        with open(directory/f'{name}.s2p','w') as file:
            file.write('! Port 1 RF_IN, port 2 RF_OUT_DC_IN; DC_OUT RF open\n# Hz S RI R 50\n')
            for freq,*values in zip(f,s11,s21,s12,s22):
                file.write(f'{freq:.0f} '+' '.join(f'{v:.10g}' for z in values for v in (z.real,z.imag))+'\n')
        for freq in (30,32.55,50,55):
            idx=np.argmin(abs(freq-f/1e6))
            print(name,freq,*(round(float(v[idx]),4) for v in [db(s11),db(s21),db(s22),swr(s11),swr(s22)]))
        for label,s,color in [('S₁₁',s11,'C0'),('S₂₁',s21,'C2'),('S₂₂',s22,'C1')]:
            line='-' if parasitics else '--'
            axes[0].plot(f/1e6,db(s),line,color=color,label=label if parasitics else None)
            if label!='S₂₁':
                axes[1].plot(f/1e6,swr(s),line,color=color,label=label if parasitics else None)
for ax in axes:
    ax.axvspan(30,55,color='0.92',zorder=0)
    ax.grid(alpha=.2)
    ax.legend()
axes[0].set_ylabel('S-parameter magnitude (dB)')
axes[1].set_ylabel('VSWR')
axes[1].set_xlabel('Frequency (MHz)')
axes[1].set(xlim=(10,120),ylim=(1,3))
fig.savefig(directory/'head-biastee.png',dpi=175)
