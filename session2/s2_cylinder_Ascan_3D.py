"""Session 2 - the running example in full 3D (Python API version).

This is s2_cylinder_Ascan_3D.in written with the Python API, line for line: each object
is followed by the hash command it replaces, with the same numbers.

Run:  python s2_cylinder_Ascan_3D.py
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s2_cylinder_Ascan_3D_api")  # name of the output file

scene = gprMax.Scene()

scene.add(gprMax.Title(name="A-scan from a metal cylinder buried in a dielectric half-space (3D)"))
# title: A-scan from a metal cylinder buried in a dielectric half-space (3D)
scene.add(gprMax.Domain(p1=(0.240, 0.210, 0.200)))
# domain: 0.240 0.210 0.200
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002
scene.add(gprMax.TimeWindow(time=3e-9))
# time_window: 3e-9

scene.add(gprMax.Material(er=6, se=0, mr=1, sm=0, id="half_space"))
# material: 6 0 1 0 half_space

scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
# waveform: ricker 1 1.5e9 my_ricker
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, 0.170, 0.100), waveform_id="my_ricker"))
# hertzian_dipole: z 0.100 0.170 0.100 my_ricker
scene.add(gprMax.Rx(p1=(0.140, 0.170, 0.100)))
# rx: 0.140 0.170 0.100

scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, 0.170, 0.200), material_id="half_space"))
# box: 0 0 0 0.240 0.170 0.200 half_space
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0.020), p2=(0.120, 0.080, 0.180), r=0.010, material_id="pec"))
# cylinder: 0.120 0.080 0.020 0.120 0.080 0.180 0.010 pec

scene.add(
    gprMax.GeometryView(
        p1=(0, 0, 0),
        p2=(0.240, 0.210, 0.200),
        dl=(0.002, 0.002, 0.002),
        filename="s2_cylinder_Ascan_3D_api",
        output_type="n",
    )
)
# geometry_view: 0 0 0 0.240 0.210 0.200 0.002 0.002 0.002 s2_cylinder_Ascan_3D_api n

# Run the model
gprMax.run(scenes=[scene], n=1, outputfile=fn)
