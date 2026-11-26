"""A generic GPR antenna for the workshop, built as a reusable Python function.

    from workshop_antenna import workshop_antenna
    for obj in workshop_antenna(x, y, z, flare_angle=60, shield=True, absorber=True):
        scene.add(obj)

The antenna lies in the x-y plane at height z, with its arms along y, so it
radiates a y-polarised field. It radiates both up and down unless shielded;
the shield is a metal box above the element, open towards -z (the ground).

    flare_angle = 0      thin-wire dipole              (resonant: rings)
    flare_angle > 0      bow-tie                       (broadband: rings less)
    shield=True          metal cavity over the element (rings again)
    absorber=True        lossy block in the cavity     (ringing damped)
    termination=100      arm ends joined to the shield through resistors (cleaner still)

With the defaults, the five build stages of s3_antenna_stages.py reproduce
the hash-command files s3_live_stage1.in to s3_live_stage5.in exactly.

Designed for a 2 mm grid. Everything is snapped to the grid.
"""

from math import radians, tan

import gprMax


def workshop_antenna(
    x,
    y,
    z,
    flare_angle=60,
    arm_length=0.048,
    shield=False,
    absorber=False,
    shield_height=0.030,
    absorber_er=3.0,
    absorber_sigma=0.1,
    resistance=50,
    termination=None,
    frequency=1e9,
    receiver=False,
    name="ant",
    dl=0.002,
):
    """Returns the list of gprMax objects that make up the antenna.

    Args:
        x, y, z: position of the feed (centre of the antenna) [m].
        flare_angle: full opening angle of each bow-tie arm [degrees].
            Zero gives a thin-wire dipole.
        arm_length: length of each arm [m]. Sets the resonant frequency.
        shield: add a metal cavity above the element, open towards -z.
        absorber: fill the cavity with a lossy dielectric.
        shield_height: depth of the cavity [m].
        absorber_er, absorber_sigma: relative permittivity and conductivity
            [S/m] of the absorber.
        resistance: internal resistance of the feed [Ohm].
        termination: if given (and shield=True), the end of each arm is
            connected to the shield wall through a resistor of this value
            [Ohm]. Zero joins them with metal. None leaves the arms open-ended.
        frequency: centre frequency of the Gaussian feed pulse [Hz].
        receiver: if True the feed is replaced by an output point (Ey in the
            feed gap), i.e. this antenna listens instead of transmitting.
        name: prefix that keeps ids unique when several antennas are used.
        dl: spatial discretisation of the model [m].
    """

    def snap(value):
        return round(round(value / dl) * dl, 6)

    x, y, z = snap(x), snap(y), snap(z)
    arm = snap(arm_length)
    half_width = snap(arm * tan(radians(flare_angle) / 2))  # half the width of the bow-tie base
    objects = []

    # --- Cavity dimensions (inner half-sizes), with 12 mm clearance to the element
    hx = half_width + 0.012
    hy = arm + dl + 0.012
    top = snap(z + shield_height)

    # --- 1. Absorber: a lossy block one cell clear of the shield and the element,
    #        so the order in which it is painted does not matter
    if shield and absorber:
        objects.append(gprMax.Material(er=absorber_er, se=absorber_sigma, mr=1, sm=0, id=f"{name}_absorber"))
        objects.append(
            gprMax.Box(
                p1=(x - hx + dl, y - hy + dl, z + dl),
                p2=(x + hx - dl, y + hy - dl, top - dl),
                material_id=f"{name}_absorber",
            )
        )

    # --- 2. Shield: a top plate and four walls, open at the bottom
    if shield:
        objects.extend(
            [
                gprMax.Plate(p1=(x - hx, y - hy, top), p2=(x + hx, y + hy, top), material_id="pec"),
                gprMax.Plate(p1=(x - hx, y - hy, z), p2=(x - hx, y + hy, top), material_id="pec"),
                gprMax.Plate(p1=(x + hx, y - hy, z), p2=(x + hx, y + hy, top), material_id="pec"),
                gprMax.Plate(p1=(x - hx, y - hy, z), p2=(x + hx, y - hy, top), material_id="pec"),
                gprMax.Plate(p1=(x - hx, y + hy, z), p2=(x + hx, y + hy, top), material_id="pec"),
            ]
        )

    # --- 3. The element: two arms along y with a one-cell feed gap between them
    #        The gap is the Ey edge from (x, y, z) to (x, y + dl, z).
    if half_width > 0:
        # bow-tie: two triangular PEC patches, apex at the feed
        objects.append(
            gprMax.Triangle(
                p1=(x, y + dl, z),
                p2=(x - half_width, y + dl + arm, z),
                p3=(x + half_width, y + dl + arm, z),
                thickness=0,
                material_id="pec",
            )
        )
        objects.append(
            gprMax.Triangle(
                p1=(x, y, z),
                p2=(x - half_width, y - arm, z),
                p3=(x + half_width, y - arm, z),
                thickness=0,
                material_id="pec",
            )
        )
    # a wire along the axis of each arm (this alone is the dipole)
    objects.append(gprMax.Edge(p1=(x, y + dl, z), p2=(x, y + dl + arm, z), material_id="pec"))
    objects.append(gprMax.Edge(p1=(x, y - arm, z), p2=(x, y, z), material_id="pec"))
    # keep the feed gap open
    objects.append(gprMax.Edge(p1=(x, y, z), p2=(x, y + dl, z), material_id="free_space"))

    # --- 3b. Optional resistive termination of each arm on the shield wall:
    #         a wire from the arm end to the wall whose last cell is a resistor.
    #         A resistor R on one cell edge is a material of conductivity 1 / (R * dl).
    #         termination=0 joins the arms to the wall with metal (a direct short).
    if shield and termination is not None:
        if termination > 0:
            objects.append(gprMax.Material(er=1, se=1 / (termination * dl), mr=1, sm=0, id=f"{name}_resistor"))
            resistor = f"{name}_resistor"
        else:
            resistor = "pec"
        upper_end, upper_wall = snap(y + dl + arm), snap(y + hy)
        lower_end, lower_wall = snap(y - arm), snap(y - hy)
        objects.append(gprMax.Edge(p1=(x, upper_end, z), p2=(x, upper_wall - dl, z), material_id="pec"))
        objects.append(gprMax.Edge(p1=(x, upper_wall - dl, z), p2=(x, upper_wall, z), material_id=resistor))
        objects.append(gprMax.Edge(p1=(x, lower_wall + dl, z), p2=(x, lower_end, z), material_id="pec"))
        objects.append(gprMax.Edge(p1=(x, lower_wall, z), p2=(x, lower_wall + dl, z), material_id=resistor))

    # --- 4. Feed (transmitter) or output point (receiver)
    if receiver:
        objects.append(gprMax.Rx(p1=(x, y, z), id=f"{name}_rx", outputs=["Ey"]))
    else:
        objects.append(gprMax.Waveform(wave_type="gaussian", amp=1, freq=frequency, id=f"{name}_pulse"))
        objects.append(
            gprMax.VoltageSource(
                polarisation="y", p1=(x, y, z), resistance=resistance, waveform_id=f"{name}_pulse", id=f"{name}_feed"
            )
        )

    return objects
