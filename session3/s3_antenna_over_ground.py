"""Session 3 - putting it together: the workshop antenna over a buried cylinder.

A transmitter and a receiver antenna, 90 mm apart, sit 4 mm above a
half-space (er = 9) containing a metal cylinder 100 mm deep. The model is 3D
with z vertical. The antenna arms lie along y, parallel to the cylinder, and
the survey line runs along x: the perpendicular broadside arrangement.

The permittivity and depth are chosen so that the reflection from the
cylinder arrives after the direct signal between the antennas has died away,
so the hyperbola can be seen in the raw B-scan with no processing.

    --antenna good       the finished antenna (build stage 5): bow-tie, shield,
                         absorber, arms joined to the shield through resistors (default)
    --antenna bad        build stage 3: bow-tie and shield only
    --antenna hertzian   ideal Hertzian dipole and a point receiver (Session 2 style)
    --no-target          the same model without the cylinder
    --bscan N            N traces along x, centred on the cylinder
    --step 0.015         trace spacing of the B-scan [m]
    --restart I          continue an interrupted B-scan from trace number I
    --er 9               relative permittivity of the half-space
    --depth 0.100        depth of the cylinder axis [m]; the ground is made
                         thicker automatically for deeper targets
    --xsize 0.500        length of the model along the survey line [m]
    --time 8e-9          time window [s]
    --geometry           write the geometry file only

Examples:
    python s3_antenna_over_ground.py
    python s3_antenna_over_ground.py --antenna bad
    python s3_antenna_over_ground.py --bscan 17
    python -m gprMax.toolboxes.Utilities.outputfiles_merge s3_ground_good_Bscan --remove-files
    python ../tools/plot_antenna_bscan.py s3_ground_good_Bscan_merged.h5

Every trace of an antenna B-scan rebuilds the geometry, because the antenna
moves. Each trace takes about as long as one A-scan (about 90 s on 2 cores).
"""

import argparse
from pathlib import Path

import gprMax
from workshop_antenna import workshop_antenna

here = Path(__file__).parent

p = argparse.ArgumentParser(description="Workshop antenna over a buried cylinder")
p.add_argument("--antenna", choices=("good", "bad", "hertzian"), default="good")
p.add_argument("--no-target", action="store_true")
p.add_argument("--bscan", type=int, default=0, metavar="N")
p.add_argument("--step", type=float, default=0.015)
p.add_argument("--er", type=float, default=9, help="relative permittivity of the half-space")
p.add_argument("--depth", type=float, default=0.100, help="depth of the cylinder axis [m]")
p.add_argument("--time", type=float, default=8e-9, help="time window [s]")
p.add_argument("--xsize", type=float, default=0.500, help="length of the model along the survey line [m]")
p.add_argument("--restart", type=int, default=1, metavar="I")
p.add_argument("--geometry", action="store_true")
args = p.parse_args()

dl = 0.002
depth = args.depth  # depth of the cylinder axis below the surface [m]
surface = max(0.140, round(depth + 0.060, 3))  # thickness of the ground in the model [m]
domain = (args.xsize, 0.220, round(surface + 0.080, 3))
height = 0.004  # antenna elements above the surface [m]
separation = 0.090  # transmitter-receiver distance [m]
x_target = args.xsize / 2  # the cylinder is in the middle of the survey line
y_mid = domain[1] / 2
z_ant = surface + height

# Both designs use the 50 Ohm feed of the build stages
designs = {
    "good": dict(flare_angle=60, shield=True, absorber=True, termination=100),
    "bad": dict(flare_angle=60, shield=True, absorber=False),
}


def build_scene(x_centre):
    """Returns the scene with the antenna pair centred at x_centre."""
    scene = gprMax.Scene()
    scene.add(gprMax.Title(name=f"Antenna ({args.antenna}) over a buried cylinder"))
    scene.add(gprMax.Domain(p1=domain))
    scene.add(gprMax.Discretisation(p1=(dl, dl, dl)))
    scene.add(gprMax.TimeWindow(time=args.time))

    # Ground first, then the target, then the antennas
    scene.add(gprMax.Material(er=args.er, se=0, mr=1, sm=0, id="half_space"))
    scene.add(gprMax.Box(p1=(0, 0, 0), p2=(domain[0], domain[1], surface), material_id="half_space"))
    if not args.no_target:
        scene.add(
            gprMax.Cylinder(
                p1=(x_target, 0, surface - depth), p2=(x_target, domain[1], surface - depth), r=0.010, material_id="pec"
            )
        )

    x_tx, x_rx = x_centre - separation / 2, x_centre + separation / 2
    if args.antenna == "hertzian":
        scene.add(gprMax.Waveform(wave_type="ricker", amp=1, freq=1e9, id="my_ricker"))
        scene.add(gprMax.HertzianDipole(polarisation="y", p1=(x_tx, y_mid, z_ant), waveform_id="my_ricker"))
        scene.add(gprMax.Rx(p1=(x_rx, y_mid, z_ant), outputs=["Ey"]))
    else:
        design = designs[args.antenna]
        for obj in workshop_antenna(x_tx, y_mid, z_ant, name="tx", **design):
            scene.add(obj)
        for obj in workshop_antenna(x_rx, y_mid, z_ant, name="rx", receiver=True, **design):
            scene.add(obj)
    return scene


name = f"s3_ground_{args.antenna}" + ("_no_target" if args.no_target else "")
if args.er != 9:
    name += f"_er{args.er:g}"
if args.depth != 0.100:
    name += f"_d{round(args.depth * 1000)}"
if args.xsize != 0.500:
    name += f"_x{round(args.xsize * 1000)}"

if args.geometry:
    scene = build_scene(x_target)
    scene.add(gprMax.GeometryView(p1=(0, 0, 0), p2=domain, dl=(dl, dl, dl), filename=name, output_type="n"))
    gprMax.run(scenes=[scene], n=1, geometry_only=True, outputfile=here / name)
elif args.bscan:
    # one scene per trace: the antenna geometry moves with the survey position
    first = x_target - (args.bscan - 1) * args.step / 2
    scenes = [build_scene(first + i * args.step) for i in range(args.bscan)]
    scenes = scenes[args.restart - 1 :]  # traces still to compute
    gprMax.run(scenes=scenes, n=len(scenes), i=args.restart, outputfile=here / (name + "_Bscan"))
else:
    gprMax.run(scenes=[build_scene(x_target)], n=1, outputfile=here / name)
