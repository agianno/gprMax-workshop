"""Session 3 - the running example with a one-pole Debye half-space (Python API version).

This is s3_debye_halfspace.in written with the Python API, line for line: each object
is followed by the hash command it replaces, with the same numbers.

Run:  python s3_debye_halfspace.py
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s3_debye_halfspace_api")  # name of the output file
inf = float("inf")  # marks the invariant (z) axis of a 2D model

scene = gprMax.Scene()

scene.add(gprMax.Title(name="A-scan from a metal cylinder in a dispersive (Debye) half-space"))
# title: A-scan from a metal cylinder in a dispersive (Debye) half-space
scene.add(gprMax.DomainMode(mode="TM"))
# domain_mode: TM
scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
# domain: 0.240 0.210 inf
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002
scene.add(gprMax.TimeWindow(time=4e-9))
# time_window: 4e-9

scene.add(gprMax.Material(er=4, se=0, mr=1, sm=0, id="half_space"))
# material: 4 0 1 0 half_space
scene.add(gprMax.AddDebyeDispersion(poles=1, er_delta=[4], tau=[50e-12], material_ids=["half_space"]))
# add_dispersion_debye: 1 4 50e-12 half_space

scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
# waveform: ricker 1 1.5e9 my_ricker
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, 0.170, inf), waveform_id="my_ricker"))
# hertzian_dipole: z 0.100 0.170 inf my_ricker
scene.add(gprMax.Rx(p1=(0.140, 0.170, inf)))
# rx: 0.140 0.170 inf

scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, 0.170, inf), material_id="half_space"))
# box: 0 0 0 0.240 0.170 inf half_space
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))
# cylinder: 0.120 0.080 0 0.120 0.080 inf 0.010 pec

# Run the model
gprMax.run(scenes=[scene], n=1, outputfile=fn)
