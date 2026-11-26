"""Session 2 - B-scan over the buried cylinder (Python API version).

Merge:  python -m gprMax.toolboxes.Utilities.outputfiles_merge s2_cylinder_Bscan_2D_api --remove-files
Plot:   python -m gprMax.toolboxes.Plotting.plot_Bscan s2_cylinder_Bscan_2D_api_merged.h5 Ez

This is s2_cylinder_Bscan_2D.in written with the Python API, line for line: each object
is followed by the hash command it replaces, with the same numbers.

Run:  python s2_cylinder_Bscan_2D.py
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s2_cylinder_Bscan_2D_api")  # name of the output file
inf = float("inf")  # marks the invariant (z) axis of a 2D model

scene = gprMax.Scene()

scene.add(gprMax.Title(name="B-scan from a metal cylinder buried in a dielectric half-space"))
# title: B-scan from a metal cylinder buried in a dielectric half-space
scene.add(gprMax.DomainMode(mode="TM"))
# domain_mode: TM
scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
# domain: 0.240 0.210 inf
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002
scene.add(gprMax.TimeWindow(time=3e-9))
# time_window: 3e-9

scene.add(gprMax.Material(er=6, se=0, mr=1, sm=0, id="half_space"))
# material: 6 0 1 0 half_space

scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
# waveform: ricker 1 1.5e9 my_ricker
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.040, 0.170, inf), waveform_id="my_ricker"))
# hertzian_dipole: z 0.040 0.170 inf my_ricker
scene.add(gprMax.Rx(p1=(0.080, 0.170, inf)))
# rx: 0.080 0.170 inf
scene.add(gprMax.SrcSteps(p1=(0.002, 0, 0)))
# src_steps: 0.002 0 0
scene.add(gprMax.RxSteps(p1=(0.002, 0, 0)))
# rx_steps: 0.002 0 0

scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, 0.170, inf), material_id="half_space"))
# box: 0 0 0 0.240 0.170 inf half_space
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))
# cylinder: 0.120 0.080 0 0.120 0.080 inf 0.010 pec

# Run the model
gprMax.run(scenes=[scene], n=60, outputfile=fn)
# python -m gprMax s2_cylinder_Bscan_2D.in -n 60
