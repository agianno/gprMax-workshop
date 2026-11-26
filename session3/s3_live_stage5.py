"""Session 3 - live antenna build, stage 5 (Python API version).

This is s3_live_stage5.in written with the Python API, line for line: each object
is followed by the hash command it replaces, with the same numbers.

Run:  python s3_live_stage5.py
"""

from pathlib import Path

import gprMax

fn = Path(__file__).with_name("s3_live_stage5_api")  # name of the output file

scene = gprMax.Scene()

scene.add(gprMax.Title(name="Workshop antenna, stage 5: arms terminated on the shield through resistors"))
# title: Workshop antenna, stage 5: arms terminated on the shield through resistors
scene.add(gprMax.Domain(p1=(0.200, 0.220, 0.260)))
# domain: 0.200 0.220 0.260
scene.add(gprMax.Discretisation(p1=(0.002, 0.002, 0.002)))
# dx_dy_dz: 0.002 0.002 0.002
scene.add(gprMax.TimeWindow(time=8e-9))
# time_window: 8e-9

# Feed: a 50 ohm voltage source across a one-cell gap at the centre
scene.add(gprMax.Waveform(wave_type="gaussian", amp=1, freq=1e9, id="my_pulse"))
# waveform: gaussian 1 1e9 my_pulse
scene.add(
    gprMax.VoltageSource(
        polarisation="y",
        p1=(0.100, 0.110, 0.150),
        resistance=50,
        waveform_id="my_pulse",
    )
)
# voltage_source: y 0.100 0.110 0.150 50 my_pulse

# Probes: 0.10 m below the antenna (rx 1) and 0.06 m above it (rx 2)
scene.add(gprMax.Rx(p1=(0.100, 0.110, 0.050), id="below", outputs=["Ey"]))
# rx: 0.100 0.110 0.050 below Ey
scene.add(gprMax.Rx(p1=(0.100, 0.110, 0.210), id="above", outputs=["Ey"]))
# rx: 0.100 0.110 0.210 above Ey

# Fine geometry view of the antenna (shows wires and plates)
scene.add(
    gprMax.GeometryView(
        p1=(0.030, 0.030, 0.130),
        p2=(0.170, 0.190, 0.200),
        dl=(0.002, 0.002, 0.002),
        filename="s3_live_stage5_api",
        output_type="f",
    )
)
# geometry_view: 0.030 0.030 0.130 0.170 0.190 0.200 0.002 0.002 0.002 s3_live_stage5_api f

# ---- Stage 1: a dipole. Two 48 mm wires along y, with the feed gap kept open
scene.add(gprMax.Edge(p1=(0.100, 0.112, 0.150), p2=(0.100, 0.160, 0.150), material_id="pec"))
# edge: 0.100 0.112 0.150 0.100 0.160 0.150 pec
scene.add(gprMax.Edge(p1=(0.100, 0.062, 0.150), p2=(0.100, 0.110, 0.150), material_id="pec"))
# edge: 0.100 0.062 0.150 0.100 0.110 0.150 pec
scene.add(gprMax.Edge(p1=(0.100, 0.110, 0.150), p2=(0.100, 0.112, 0.150), material_id="free_space"))
# edge: 0.100 0.110 0.150 0.100 0.112 0.150 free_space

# ---- Stage 2: a bow-tie. A triangular metal patch on each arm, apex at the feed,
# flare angle 60 degrees (base 56 mm wide)
scene.add(
    gprMax.Triangle(
        p1=(0.100, 0.112, 0.150),
        p2=(0.072, 0.160, 0.150),
        p3=(0.128, 0.160, 0.150),
        thickness=0,
        material_id="pec",
    )
)
# triangle: 0.100 0.112 0.150 0.072 0.160 0.150 0.128 0.160 0.150 0 pec
scene.add(
    gprMax.Triangle(
        p1=(0.100, 0.110, 0.150),
        p2=(0.072, 0.062, 0.150),
        p3=(0.128, 0.062, 0.150),
        thickness=0,
        material_id="pec",
    )
)
# triangle: 0.100 0.110 0.150 0.072 0.062 0.150 0.128 0.062 0.150 0 pec

# ---- Stage 3: a shield. A metal box 30 mm deep over the bow-tie, open at the bottom:
# one top plate and four walls
scene.add(gprMax.Plate(p1=(0.060, 0.048, 0.180), p2=(0.140, 0.172, 0.180), material_id="pec"))
# plate: 0.060 0.048 0.180 0.140 0.172 0.180 pec
scene.add(gprMax.Plate(p1=(0.060, 0.048, 0.150), p2=(0.060, 0.172, 0.180), material_id="pec"))
# plate: 0.060 0.048 0.150 0.060 0.172 0.180 pec
scene.add(gprMax.Plate(p1=(0.140, 0.048, 0.150), p2=(0.140, 0.172, 0.180), material_id="pec"))
# plate: 0.140 0.048 0.150 0.140 0.172 0.180 pec
scene.add(gprMax.Plate(p1=(0.060, 0.048, 0.150), p2=(0.140, 0.048, 0.180), material_id="pec"))
# plate: 0.060 0.048 0.150 0.140 0.048 0.180 pec
scene.add(gprMax.Plate(p1=(0.060, 0.172, 0.150), p2=(0.140, 0.172, 0.180), material_id="pec"))
# plate: 0.060 0.172 0.150 0.140 0.172 0.180 pec

# ---- Stage 4: absorber. A lossy block (er = 3, sigma = 0.1 S/m) inside the cavity.
# It stays one cell clear of the metal, because a box painted later
# would overwrite any plate or wire it touches.
scene.add(gprMax.Material(er=3, se=0.1, mr=1, sm=0, id="absorber"))
# material: 3 0.1 1 0 absorber
scene.add(gprMax.Box(p1=(0.062, 0.050, 0.152), p2=(0.138, 0.170, 0.178), material_id="absorber"))
# box: 0.062 0.050 0.152 0.138 0.170 0.178 absorber

# ---- Stage 5: resistors. A wire from the end of each arm to the shield wall;
# its last cell is a 100 ohm resistor. A resistor R on one cell edge is a
# material of conductivity 1 / (R x cell size) = 1 / (100 x 0.002) = 5 S/m.
scene.add(gprMax.Material(er=1, se=5, mr=1, sm=0, id="resistor"))
# material: 1 5 1 0 resistor
scene.add(gprMax.Edge(p1=(0.100, 0.160, 0.150), p2=(0.100, 0.170, 0.150), material_id="pec"))
# edge: 0.100 0.160 0.150 0.100 0.170 0.150 pec
scene.add(gprMax.Edge(p1=(0.100, 0.170, 0.150), p2=(0.100, 0.172, 0.150), material_id="resistor"))
# edge: 0.100 0.170 0.150 0.100 0.172 0.150 resistor
scene.add(gprMax.Edge(p1=(0.100, 0.050, 0.150), p2=(0.100, 0.062, 0.150), material_id="pec"))
# edge: 0.100 0.050 0.150 0.100 0.062 0.150 pec
scene.add(gprMax.Edge(p1=(0.100, 0.048, 0.150), p2=(0.100, 0.050, 0.150), material_id="resistor"))
# edge: 0.100 0.048 0.150 0.100 0.050 0.150 resistor

# Run the model
gprMax.run(scenes=[scene], n=1, outputfile=fn)
