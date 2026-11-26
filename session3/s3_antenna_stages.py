"""Session 3 - from a ringing dipole to a well-behaved shielded antenna (API version).

The same five stages as the live build files s3_live_stage1.in to
s3_live_stage5.in, made with the function workshop_antenna(). Every stage
puts the antenna in free space with a 50 Ohm feed and records Ey at two
probes: 0.10 m below the antenna (rx 1) and 0.06 m above it (rx 2).

    Stage 1   thin-wire dipole                           python s3_antenna_stages.py --stage 1
    Stage 2   bow-tie, flare angle 60 degrees            python s3_antenna_stages.py --stage 2
    Stage 3   bow-tie + metal shield                     python s3_antenna_stages.py --stage 3
    Stage 4   + absorber in the cavity                   python s3_antenna_stages.py --stage 4
    Stage 5   + 100 Ohm resistors from arms to shield    python s3_antenna_stages.py --stage 5

Things to change:
    --flare 30          flare angle of the bow-tie [degrees]        (stages 2 to 5)
    --arm 0.060         arm length [m]                              (try it in stage 1)
    --resistance 200    feed resistance [Ohm]
    --height 0.050      depth of the shield cavity [m]              (stages 3 to 5)
    --sigma 0.4         absorber conductivity [S/m]                 (stages 4 and 5)
    --termination 50    resistor from each arm end to the shield [Ohm]; 0 is a metal link
                        (default: none in stages 1 to 4, 100 in stage 5)
    --geometry          write the geometry file only, to look at it in ParaView
    --tag text          added to the output name, to keep several variants

Compare stages:
    python ../tools/compare_ascans.py s3_antenna_stage1.h5 s3_antenna_stage2.h5 --component Ey
Feed quantities (S11, input impedance) of one stage:
    python -m gprMax.toolboxes.Plotting.plot_port s3_antenna_stage2.h5 --fmin 0.2e9 --fmax 3e9
"""

import argparse
from pathlib import Path

import gprMax
from workshop_antenna import workshop_antenna

here = Path(__file__).parent

p = argparse.ArgumentParser(description="Antenna build stages for Session 3")
p.add_argument("--stage", type=int, choices=(1, 2, 3, 4, 5), required=True)
p.add_argument("--flare", type=float, default=60)
p.add_argument("--arm", type=float, default=0.048)
p.add_argument("--resistance", type=float, default=50, help="feed resistance [Ohm]")
p.add_argument("--sigma", type=float, default=0.1)
p.add_argument("--height", type=float, default=0.030, help="depth of the shield cavity [m]")
p.add_argument("--termination", type=float, default=None, help="resistor from each arm end to the shield [Ohm]")
p.add_argument("--time", type=float, default=8e-9, help="time window [s]")
p.add_argument("--geometry", action="store_true")
p.add_argument("--tag", default="")
args = p.parse_args()

if args.termination is None and args.stage == 5:
    args.termination = 100

dl = 0.002
domain = (0.200, 0.220, 0.260)
feed = (0.100, 0.110, 0.150)  # position of the antenna feed

name = f"s3_antenna_stage{args.stage}" + (f"_{args.tag}" if args.tag else "")

scene = gprMax.Scene()
scene.add(gprMax.Title(name=name))
scene.add(gprMax.Domain(p1=domain))
scene.add(gprMax.Discretisation(p1=(dl, dl, dl)))
scene.add(gprMax.TimeWindow(time=args.time))

antenna = workshop_antenna(
    *feed,
    flare_angle=0 if args.stage == 1 else args.flare,
    arm_length=args.arm,
    shield=args.stage >= 3,
    absorber=args.stage >= 4,
    absorber_sigma=args.sigma,
    shield_height=args.height,
    resistance=args.resistance,
    termination=args.termination,
)
for obj in antenna:
    scene.add(obj)

# Probes: rx1 below the antenna, rx2 above it
scene.add(gprMax.Rx(p1=(feed[0], feed[1], feed[2] - 0.100), id="below", outputs=["Ey"]))
scene.add(gprMax.Rx(p1=(feed[0], feed[1], feed[2] + 0.060), id="above", outputs=["Ey"]))

if args.geometry:
    # 'f' (fine) shows the metal edges and plates, which have no thickness
    scene.add(
        gprMax.GeometryView(
            p1=(0.030, 0.030, 0.130), p2=(0.170, 0.190, 0.200), dl=(dl, dl, dl), filename=name, output_type="f"
        )
    )

gprMax.run(scenes=[scene], n=1, geometry_only=args.geometry, outputfile=here / name)
