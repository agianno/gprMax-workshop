"""Session 3 - heterogeneous soil with a rough surface (Python API version).

This is s3_soil_rough_Ascan_2D.in, line for line. Only the three soil
objects are new; everything else is the running example from Session 2.

Run:      python s3_soil_rough_Ascan_2D.py
Compare:  python ../tools/compare_ascans.py ../session1/s1_cylinder_Ascan_2D.h5 s3_soil_rough_Ascan_2D_api.h5
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s3_soil_rough_Ascan_2D_api")
inf = float("inf")

scene = gprMax.Scene()
scene.add(gprMax.Title(name="A-scan from a metal cylinder buried in a heterogeneous soil"))
scene.add(gprMax.DomainMode(mode="TM"))
scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
scene.add(gprMax.TimeWindow(time=4e-9))

# Source and receiver at 0.172 m: one cell above the highest point the
# rough surface can reach (0.170 m), so they are never on or in the soil
scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.100, 0.172, inf), waveform_id="my_ricker"))
scene.add(gprMax.Rx(p1=(0.140, 0.172, inf)))

# ---- 1. The soil: a mixing model
scene.add(
    gprMax.SoilPeplinski(
        sand_fraction=0.5,
        clay_fraction=0.5,
        bulk_density=2.0,
        sand_density=2.66,
        water_fraction_lower=0.001,
        water_fraction_upper=0.25,
        id="my_soil",
    )
)
# soil_peplinski: 0.5 0.5 2.0 2.66 0.001 0.25 my_soil

# ---- 2. Heterogeneity: the soil distributed in a box with fractal statistics
scene.add(
    gprMax.FractalBox(
        p1=(0, 0, 0),
        p2=(0.240, 0.166, inf),
        frac_dim=1.5,
        weighting=[1, 1, 1],
        n_materials=50,
        mixing_model_id="my_soil",
        id="my_soil_box",
        seed=42,
    )
)
# fractal_box: 0 0 0 0.240 0.166 inf 1.5 1 1 1 50 my_soil my_soil_box 42

# ---- 3. A rough surface on the top face of that box
scene.add(
    gprMax.AddSurfaceRoughness(
        p1=(0, 0.166, 0),
        p2=(0.240, 0.166, inf),
        frac_dim=1.5,
        weighting=[1, 1],
        limits=[0.160, 0.170],
        fractal_box_id="my_soil_box",
        seed=7,
    )
)
# add_surface_roughness: 0 0.166 0 0.240 0.166 inf 1.5 1 1 0.160 0.170 my_soil_box 7

# The target is painted after the soil
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))

gprMax.run(scenes=[scene], n=1, outputfile=fn)
