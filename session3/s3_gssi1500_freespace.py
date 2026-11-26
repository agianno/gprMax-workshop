"""Session 3 - an existing antenna model: the GSSI 1.5 GHz-like antenna.

The library model from the gprMax GPR antenna toolbox, in free space, on the
same 2 mm grid as the workshop antenna. Its receiver output is Ey between
the arms of the receiver bow-tie; a second output point 0.10 m below the
antenna records the radiated pulse.

Run:      python s3_gssi1500_freespace.py
          python s3_gssi1500_freespace.py --geometry
Compare the radiated pulse with the finished workshop antenna (the probe
below the antenna is receiver 2 in this file and receiver 1 in the stage files):
    python ../tools/compare_ascans.py s3_gssi1500_freespace.h5:2 s3_live_stage5.h5:1 --component Ey --normalise
"""

import sys
from pathlib import Path

import gprMax
from gprMax.toolboxes.GPRAntennaModels.GSSI import antenna_like_GSSI_1500

fn = Path(__file__).with_suffix("")
dl = 0.002
domain = (0.260, 0.220, 0.260)
position = (0.130, 0.110, 0.150)  # centre of the antenna in x-y, bottom of its skid in z

scene = gprMax.Scene()
scene.add(gprMax.Title(name="GSSI 1.5 GHz-like antenna in free space"))
scene.add(gprMax.Domain(p1=domain))
scene.add(gprMax.Discretisation(p1=(dl, dl, dl)))
scene.add(gprMax.TimeWindow(time=8e-9))

for obj in antenna_like_GSSI_1500(*position, resolution=dl):
    scene.add(obj)

# Probe 0.10 m below the antenna
scene.add(gprMax.Rx(p1=(position[0], position[1], position[2] - 0.100), id="below", outputs=["Ey"]))

geometry_only = "--geometry" in sys.argv
if geometry_only:
    scene.add(gprMax.GeometryView(p1=(0, 0, 0), p2=domain, dl=(dl, dl, dl), filename=fn.name, output_type="n"))

gprMax.run(scenes=[scene], n=1, geometry_only=geometry_only, outputfile=fn)
