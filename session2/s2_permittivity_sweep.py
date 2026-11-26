"""Session 2 - parameter sweep over the permittivity of the half-space.

Run:      python s2_permittivity_sweep.py
Compare:  python ../tools/compare_ascans.py s2_sweep_er4.h5 s2_sweep_er9.h5 s2_sweep_er16.h5 s2_sweep_er25.h5

Watch the "Spatial-resolution analysis" line gprMax prints for each run:
the cells per wavelength fall as the permittivity rises. The time window is
lengthened with the permittivity so the reflection is always recorded.
"""

from math import sqrt
from pathlib import Path

import gprMax

here = Path(__file__).parent
inf = float("inf")
c = 299792458

depth = 0.090  # depth of the cylinder axis [m]
surface = 0.170

for er in (4, 9, 16, 25):
    # two-way travel time to the target plus 1.5 ns for the pulse
    time_window = 2 * depth * sqrt(er) / c + 1.5e-9

    scene = gprMax.Scene()
    scene.add(gprMax.Title(name=f"A-scan, half-space permittivity {er}"))
    scene.add(gprMax.DomainMode(mode="TM"))
    scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
    scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
    scene.add(gprMax.TimeWindow(time=time_window))

    scene.add(gprMax.Material(er=er, se=0, mr=1, sm=0, id="half_space"))

    scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
    scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, surface, inf), waveform_id="my_ricker"))
    scene.add(gprMax.Rx(p1=(0.140, surface, inf)))

    scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, surface, inf), material_id="half_space"))
    scene.add(
        gprMax.Cylinder(p1=(0.120, surface - depth, 0), p2=(0.120, surface - depth, inf), r=0.010, material_id="pec")
    )

    gprMax.run(scenes=[scene], n=1, outputfile=here / f"s2_sweep_er{er}")
