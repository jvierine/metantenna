# Antenna-head X bias tee

Run from the repository root with ngspice on PATH and NumPy, h5py, and Matplotlib installed in the base Conda environment.

```sh
conda run -n base python variants/hardware/pcb/preamp/rev-0/simulation/spice/head-biastee/sweep.py --output /tmp/surtr-head-biastee
```

Port 1 is RF_IN (upstream of C111). Port 2 is RF_OUT_DC_IN (the coax side). Both ports use 50 Ω. The external DC_OUT load beyond D104 is open at RF. The nominal lumped model includes C112, estimated diode capacitances and capacitor parasitics, and L104 loss and self-resonance. It excludes PCB interconnect parasitics and powered-load impedance beyond D104.

The script exports complex S-parameters as Touchstone and HDF5, VSWR in HDF5, the plot, and the forward and reverse SPICE decks. Solid lines show the lumped model and dashed lines show the ideal LC model. The script checks reciprocity and compares the ideal LC result against the closed-form two-port equations.

At 50 MHz the lumped model gives S11 = −28.14 dB, S21 = −0.029 dB, S22 = −28.15 dB, and VSWR of about 1.08:1 at either port.
