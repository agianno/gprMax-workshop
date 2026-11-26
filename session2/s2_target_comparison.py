"""Session 2 - same model, three different targets.

A function builds the scene; a loop calls it for each target material. This
is the first thing that is awkward with a single .in file and natural with
the API.

Run:      python s2_target_comparison.py
Compare:  python ../tools/compare_ascans.py s2_target_pec.h5 s2_target_air_void.h5 s2_target_wet_clay.h5
"""

from pathlib import Path

import gprMax

here = Path(__file__).parent
inf = float("inf")


def build_scene(target_material, depth=0.090, radius=0.010):
    """Returns the running-example scene with a chosen target.

    Args:
        target_material: id of the material filling the cylinder.
        depth: depth of the cylinder axis below the surface [m].
        radius: cylinder radius [m].
    """
    surface = 0.170

    scene = gprMax.Scene()
    scene.add(gprMax.Title(name=f"A-scan, target = {target_material}"))
    scene.add(gprMax.DomainMode(mode="TM"))
    scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
    scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
    scene.add(gprMax.TimeWindow(time=3e-9))

    scene.add(gprMax.Material(er=6, se=0, mr=1, sm=0, id="half_space"))
    if target_material == "wet_clay":
        scene.add(gprMax.Material(er=20, se=0.05, mr=1, sm=0, id="wet_clay"))

    scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
    scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, surface, inf), waveform_id="my_ricker"))
    scene.add(gprMax.Rx(p1=(0.140, surface, inf)))

    scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, surface, inf), material_id="half_space"))
    y = surface - depth
    scene.add(gprMax.Cylinder(p1=(0.120, y, 0), p2=(0.120, y, inf), r=radius, material_id=target_material))
    return scene


targets = {"pec": "pec", "air_void": "free_space", "wet_clay": "wet_clay"}

for name, material in targets.items():
    gprMax.run(scenes=[build_scene(material)], n=1, outputfile=here / f"s2_target_{name}")
