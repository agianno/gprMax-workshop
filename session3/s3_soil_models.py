"""Session 3 - heterogeneous soil models with the Python API.

One function builds the running example with a choice of ground:
homogeneous, heterogeneous (Peplinski soil in a fractal box), with or without
a rough surface. The command line selects an A-scan or a B-scan.

Examples:
    python s3_soil_models.py                       A-scan, heterogeneous soil, seed 42
    python s3_soil_models.py --seed 7              another realisation of the same soil
    python s3_soil_models.py --water 0.001 0.10    drier soil
    python s3_soil_models.py --homogeneous         reference: uniform half-space
    python s3_soil_models.py --geometry            geometry file only (open in ParaView)
    python s3_soil_models.py --bscan               B-scan, 60 traces
    python s3_soil_models.py --bscan --rough       B-scan with a rough surface

Output names describe the options, e.g. s3_soil_seed42.h5 or
s3_soil_seed42_rough_Bscan_merged.h5 (after merging).
Merge a B-scan with:
    python -m gprMax.toolboxes.Utilities.outputfiles_merge <name> --remove-files
"""

import argparse
from pathlib import Path

import gprMax

here = Path(__file__).parent
inf = float("inf")
dl = 0.002
surface = 0.170  # nominal height of the ground surface [m]
antenna_height = 0.172  # source and receiver one cell above the surface [m]


def build_scene(homogeneous=False, seed=42, water=(0.001, 0.25), rough=False, x_src=0.100, offset=0.040, step=None):
    """Returns the running example with the requested ground model.

    Args:
        homogeneous: use a uniform half-space (er = 6) instead of the soil.
        seed: random seed of the fractal distribution.
        water: (lower, upper) volumetric water fraction of the soil.
        rough: add a rough surface (heights between 0.160 m and 0.170 m).
        x_src: x position of the source [m].
        offset: source-receiver separation [m].
        step: if given, the source and receiver move by this much per run [m].
    """
    scene = gprMax.Scene()
    scene.add(gprMax.Title(name="Metal cylinder buried in a soil"))
    scene.add(gprMax.DomainMode(mode="TM"))
    scene.add(gprMax.Domain(p1=(0.240, 0.210, inf)))
    scene.add(gprMax.Discretisation(p1=(dl, dl, dl)))
    scene.add(gprMax.TimeWindow(time=4e-9))

    scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1.5e9, id="my_ricker"))
    scene.add(gprMax.HertzianDipole(polarisation="z", p1=(x_src, antenna_height, inf), waveform_id="my_ricker"))
    scene.add(gprMax.Rx(p1=(x_src + offset, antenna_height, inf)))
    if step:
        scene.add(gprMax.SrcSteps(p1=(step, 0, 0)))
        scene.add(gprMax.RxSteps(p1=(step, 0, 0)))

    if homogeneous:
        scene.add(gprMax.Material(er=6, se=0, mr=1, sm=0, id="half_space"))
        scene.add(gprMax.Box(p1=(0, 0, 0), p2=(0.240, surface, inf), material_id="half_space"))
    else:
        # soil_peplinski: 0.5 0.5 2.0 2.66 <water lower> <water upper> my_soil
        scene.add(
            gprMax.SoilPeplinski(
                sand_fraction=0.5,
                clay_fraction=0.5,
                bulk_density=2.0,
                sand_density=2.66,
                water_fraction_lower=water[0],
                water_fraction_upper=water[1],
                id="my_soil",
            )
        )
        # With a rough surface the box stops below the highest surface point
        top = 0.166 if rough else surface
        # fractal_box: 0 0 0 0.240 <top> inf 1.5 1 1 1 50 my_soil my_soil_box <seed>
        scene.add(
            gprMax.FractalBox(
                p1=(0, 0, 0),
                p2=(0.240, top, inf),
                frac_dim=1.5,
                weighting=[1, 1, 1],
                n_materials=50,
                mixing_model_id="my_soil",
                id="my_soil_box",
                seed=seed,
            )
        )
        if rough:
            # add_surface_roughness: 0 0.166 0 0.240 0.166 inf 1.5 1 1 0.160 0.170 my_soil_box <seed>
            scene.add(
                gprMax.AddSurfaceRoughness(
                    p1=(0, top, 0),
                    p2=(0.240, top, inf),
                    frac_dim=1.5,
                    weighting=[1, 1],
                    limits=[0.160, 0.170],
                    fractal_box_id="my_soil_box",
                    seed=seed,
                )
            )

    # The target is painted after the ground
    scene.add(gprMax.Cylinder(p1=(0.120, 0.080, 0), p2=(0.120, 0.080, inf), r=0.010, material_id="pec"))
    return scene


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Soil models for Session 3")
    p.add_argument("--homogeneous", action="store_true")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--water", type=float, nargs=2, default=(0.001, 0.25), metavar=("LOWER", "UPPER"))
    p.add_argument("--rough", action="store_true")
    p.add_argument("--bscan", action="store_true")
    p.add_argument("--geometry", action="store_true")
    args = p.parse_args()

    name = "s3_soil_homogeneous" if args.homogeneous else f"s3_soil_seed{args.seed}"
    if tuple(args.water) != (0.001, 0.25) and not args.homogeneous:
        name += f"_water{args.water[1]:g}"
    if args.rough and not args.homogeneous:
        name += "_rough"
    options = dict(homogeneous=args.homogeneous, seed=args.seed, water=tuple(args.water), rough=args.rough)

    if args.geometry:
        scene = build_scene(**options)
        scene.add(
            gprMax.GeometryView(p1=(0, 0, 0), p2=(0.240, 0.210, inf), dl=(dl, dl, dl), filename=name, output_type="n")
        )
        gprMax.run(scenes=[scene], n=1, geometry_only=True, outputfile=here / name)
    elif args.bscan:
        scene = build_scene(x_src=0.040, step=0.002, **options)
        gprMax.run(scenes=[scene], n=60, geometry_fixed=True, outputfile=here / (name + "_Bscan"))
    else:
        gprMax.run(scenes=[build_scene(**options)], n=1, outputfile=here / name)
