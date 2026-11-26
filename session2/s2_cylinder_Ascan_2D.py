"""Session 2 - the running example written with the Python API.

This is s1_cylinder_Ascan_2D.in, line for line. Each API object is followed
by the hash command it replaces.

Run:    python s2_cylinder_Ascan_2D.py
Plot:   python -m gprMax.toolboxes.Plotting.plot_Ascan s2_cylinder_Ascan_2D.h5
"""

from pathlib import Path

import gprMax

fn = Path(__file__)  # output files take the name of this script (see the last line)
inf = float("inf")  # marks the invariant (z) axis of a 2D model

scene = gprMax.Scene()

# 1. How big is the problem?
scene.add(gprMax.Title(name="A-scan from a metal cylinder buried in a dielectric half-space"))
scene.add(gprMax.DomainMode(mode="TM"))
# domain_mode: TM
scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
# domain: 0.240 0.210 inf

# 2. How fine must the grid be?
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002

# 3. How long must it run?
scene.add(gprMax.TimeWindow(time=3e-9))
# time_window: 3e-9

# 4. What are the media?
scene.add(gprMax.Material(er=6, se=0, mr=1, sm=0, id="half_space"))
# material: 6 0 1 0 half_space

# 5. What excites the model?
scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
# waveform: ricker 1 1.5e9 my_ricker
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, 0.170, inf), waveform_id="my_ricker"))
# hertzian_dipole: z 0.100 0.170 inf my_ricker

# 6. What do we record?
scene.add(gprMax.Rx(p1=(0.140, 0.170, inf)))
# rx: 0.140 0.170 inf

# 7. What is in the ground? Background first, target last.
scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, 0.170, inf), material_id="half_space"))
# box: 0 0 0 0.240 0.170 inf half_space
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))
# cylinder: 0.120 0.080 0 0.120 0.080 inf 0.010 pec

# 8. Look before you run
scene.add(
    gprMax.GeometryView(
        p1=(0, 0, 0),
        p2=(0.240, 0.210, inf),
        dl=(0.002, 0.002, 0.002),
        filename=fn.with_suffix("").name,
        output_type="n",
    )
)
# geometry_view: 0 0 0 0.240 0.210 inf 0.002 0.002 0.002 s2_cylinder_Ascan_2D n

# Run the model. Set geometry_only=True to build and write the geometry only.
gprMax.run(scenes=[scene], n=1, geometry_only=False, outputfile=fn.with_suffix(""))
