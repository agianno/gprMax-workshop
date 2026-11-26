"""Session 2 - a layered model generated with a loop: rebar in a concrete slab.

Three layers (air, concrete slab, sub-base) and a row of steel bars created
in a for loop. Change n_bars, spacing or cover and the model follows.

Run:    python s2_rebar_slab_Bscan.py            (B-scan, 90 traces)
        python s2_rebar_slab_Bscan.py --geometry (geometry file only)
Merge:  python -m gprMax.toolboxes.Utilities.outputfiles_merge s2_rebar_slab_Bscan
Plot:   python -m gprMax.toolboxes.Plotting.plot_Bscan s2_rebar_slab_Bscan_merged.h5 Ez
"""

import sys
from pathlib import Path

import gprMax

fn = Path(__file__).with_suffix("")
inf = float("inf")
dl = 0.002

# Geometry parameters [m]
x_size, y_size = 0.500, 0.300
surface = 0.260  # top of the slab
slab = 0.160  # slab thickness
n_bars, spacing, cover, bar_radius = 3, 0.150, 0.050, 0.008

# Survey parameters
n_traces, step, x_start, offset = 90, 0.004, 0.050, 0.040

scene = gprMax.Scene()
scene.add(gprMax.Title(name="B-scan over rebar in a concrete slab"))
scene.add(gprMax.DomainMode(mode="TM"))
scene.add(gprMax.Domain(p1=(x_size, y_size, inf)))
scene.add(gprMax.Discretisation(p1=(dl, dl, dl)))
scene.add(gprMax.TimeWindow(time=5e-9))

scene.add(gprMax.Material(er=7, se=0.01, mr=1, sm=0, id="concrete"))
scene.add(gprMax.Material(er=12, se=0.02, mr=1, sm=0, id="sub_base"))

scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(x_start, surface, inf), waveform_id="my_ricker"))
scene.add(gprMax.Rx(p1=(x_start + offset, surface, inf)))
scene.add(gprMax.SrcSteps(p1=(step, 0, 0)))
scene.add(gprMax.RxSteps(p1=(step, 0, 0)))

# Layers, bottom to top (anything not filled is free space)
scene.add(gprMax.Box(p1=(0, 0, 0), p2=(x_size, surface - slab, inf), material_id="sub_base"))
scene.add(gprMax.Box(p1=(0, surface - slab, 0), p2=(x_size, surface, inf), material_id="concrete"))

# Rebar: one cylinder per bar, centred in the model
x_first = x_size / 2 - (n_bars - 1) * spacing / 2
for i in range(n_bars):
    x = x_first + i * spacing
    y = surface - cover
    scene.add(gprMax.Cylinder(p1=(x, y, 0), p2=(x, y, inf), r=bar_radius, material_id="pec"))

if "--geometry" in sys.argv:
    # Look before you run: one geometry file, no simulation
    scene.add(
        gprMax.GeometryView(p1=(0, 0, 0), p2=(x_size, y_size, inf), dl=(dl, dl, dl), filename=fn.name, output_type="n")
    )
    gprMax.run(scenes=[scene], n=1, geometry_only=True, outputfile=fn)
else:
    gprMax.run(scenes=[scene], n=n_traces, geometry_fixed=True, outputfile=fn)
