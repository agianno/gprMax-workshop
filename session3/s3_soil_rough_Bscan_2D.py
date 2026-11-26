"""Session 3 - soil B-scan (Python API version).

Merge:  python -m gprMax.toolboxes.Utilities.outputfiles_merge s3_soil_rough_Bscan_2D_api --remove-files
Plot:   python -m gprMax.toolboxes.Plotting.plot_Bscan s3_soil_rough_Bscan_2D_api_merged.h5 Ez

This is s3_soil_rough_Bscan_2D.in written with the Python API, line for line: each object
is followed by the hash command it replaces, with the same numbers.

Run:  python s3_soil_rough_Bscan_2D.py
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s3_soil_rough_Bscan_2D_api")  # name of the output file
inf = float("inf")  # marks the invariant (z) axis of a 2D model

scene = gprMax.Scene()

scene.add(gprMax.Title(name="B-scan over a metal cylinder buried in a heterogeneous soil"))
# title: B-scan over a metal cylinder buried in a heterogeneous soil
scene.add(gprMax.DomainMode(mode="TM"))
# domain_mode: TM
scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
# domain: 0.240 0.210 inf
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002
scene.add(gprMax.TimeWindow(time=4e-9))
# time_window: 4e-9

# Source and receiver at 0.172 m: one cell above the highest point the
# rough surface can reach (0.170 m), so they are never on or in the soil
scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
# waveform: ricker 1 1.5e9 my_ricker
scene.add(gprMax.HertzianDipole(polarisation="z", p1=(0.040, 0.172, inf), waveform_id="my_ricker"))
# hertzian_dipole: z 0.040 0.172 inf my_ricker
scene.add(gprMax.Rx(p1=(0.080, 0.172, inf)))
# rx: 0.080 0.172 inf
scene.add(gprMax.SrcSteps(p1=(0.002, 0, 0)))
# src_steps: 0.002 0 0
scene.add(gprMax.RxSteps(p1=(0.002, 0, 0)))
# rx_steps: 0.002 0 0

# Soil: sand fraction 0.5, clay fraction 0.5, bulk density 2.0 g/cm3,
# sand particle density 2.66 g/cm3, volumetric water content 0.1% to 25%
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

# Fractal box: fractal dimension 1.5, equal weighting in x y z,
# 50 materials taken from the soil model, random seed 42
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

# Rough surface on the top (y) face of the fractal box: the surface height
# varies between 0.160 m and 0.170 m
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

# Target painted after the soil
scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))
# cylinder: 0.120 0.080 0 0.120 0.080 inf 0.010 pec

# Run the model
gprMax.run(scenes=[scene], n=60, geometry_fixed=True, outputfile=fn)
# python -m gprMax s3_soil_rough_Bscan_2D.in -n 60 --geometry-fixed
