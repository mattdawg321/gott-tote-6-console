#!/usr/bin/env python3
"""Gott Tote 6 bench console.

Replica of the bolted tray: tall cooler bin, low rails with a hand hole,
a sculpted front pod (large well, small well, shallow center tray), a side
ear, and a curved seat hook. Pieces bolt together on the rails.

Original geometry. No third-party names, logos, or part numbers.
Printer: Bambu Lab H2C. Each piece fits the smaller nozzle area.
"""

from __future__ import annotations

import os

import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
IN = 25.4

# Gott Tote 6 (model 1806), the measured listing: 10.5 in long, 7.5 in wide.
# Pocket is that plus a little air so the cooler drops between the rails.
COOLER_L = 10.5 * IN
COOLER_W = 7.5 * IN
POCKET_L = COOLER_L + 14.0  # 280.7 mm, 2 mm longer at each end for cure shrink
POCKET_W = COOLER_W + 13.0  # 203.5 mm, 2 mm wider on each side for cure shrink
POCKET_Y0 = 6.0

# Outer tray is 2 mm past the old edge on every side. Screw holes are not scaled.
OW = 9.25 * IN + 4.0  # 238.95
RAIL_T = (OW - POCKET_W) / 2
NOSE = 493.9
BACK = -2.0

WALL = 8.0
FLOOR = 6.0
RAIL_H = 28.0
R_CURVE = 50.0
BIN_H = RAIL_H + R_CURVE  # 78 mm of grab on a 9 in cooler
CUP_H = 72.0

# y = 0 is the back of the bin. +y runs toward the cup pod.
Y_WIN0 = 118.0
Y_WIN1 = 236.0
Y_CURVE0 = 96.0
Y_CURVE1 = Y_CURVE0 + R_CURVE  # 146
J1 = 168.0
J2 = 257.9  # another 3/4 in off the bridge. Cooler nose is just short of the cup pod.
LAP = 32.0
CUP_Y0 = J2 + LAP  # 282, just past the cooler nose
SPLIT = 14.0
GAP = 0.35

CLR_R = 2.35
PILOT_R = 1.75
CB_R = 4.9
CB_D = 2.6

BED_H2C_X = 305.0
BED_H2C_Y = 320.0

# Cubby is 2 mm larger on every side than the last one. Still horizontal.
CUBBY_X0, CUBBY_X1 = -90.0, 90.0
CUBBY_Y0 = CUP_Y0 + 114.0
CUBBY_Y1 = CUBBY_Y0 + 76.0
CUBBY_FLOOR = 6.0
BIG_C = (-54.0, CUP_Y0 + 64.0)
SML_C = (54.0, CUP_Y0 + 64.0)
BIG_R = 44.0
SML_R = 44.0


def box(x0, y0, z0, x1, y1, z1):
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0, centered=False)
        .translate((x0, y0, z0))
    )


def cyl_z(x, y, z0, z1, r):
    return (
        cq.Workplane("XY")
        .center(x, y)
        .circle(r)
        .extrude(z1 - z0)
        .translate((0, 0, z0))
    )


def fuse(parts):
    acc = parts[0]
    for p in parts[1:]:
        acc = acc.union(p)
    return acc


def rail_xs():
    left = -OW / 2 + RAIL_T / 2
    right = OW / 2 - RAIL_T / 2
    return left, right


def screw_ys(joint):
    return [joint + 8.0, joint + 16.0, joint + 24.0]


def rails(y0, y1, z0, z1):
    left = box(-OW / 2, y0, z0, -OW / 2 + RAIL_T, y1, z1)
    right = box(OW / 2 - RAIL_T, y0, z0, OW / 2, y1, z1)
    return left.union(right)


def make_window():
    x0 = -OW / 2 + RAIL_T
    x1 = OW / 2 - RAIL_T
    block = box(x0 + 1.0, Y_WIN0, -4, x1 - 1.0, Y_WIN1, BIN_H + 4)
    try:
        block = block.edges("|Z").fillet(12)
    except Exception as exc:
        print("window fillet skipped:", exc)
    return block


def curve_cutter():
    cyl = (
        cq.Workplane("YZ")
        .center(Y_CURVE1, BIN_H)
        .circle(R_CURVE + 0.2)
        .extrude(OW + 80, both=True)
    )
    zone = box(-OW, Y_CURVE0 - 1, RAIL_H - 0.2, OW, Y_CURVE1 + 1, BIN_H + 20)
    return cyl.intersect(zone)


def clearance_and_counterbore(points, z_top):
    holes = None
    for x, y in points:
        shaft = cyl_z(x, y, SPLIT - 1, z_top + 1, CLR_R)
        head = cyl_z(x, y, z_top - CB_D, z_top + 1, CB_R)
        shaft = shaft.union(head)
        holes = shaft if holes is None else holes.union(shaft)
    return holes


def pilots(points):
    holes = None
    for x, y in points:
        shaft = cyl_z(x, y, SPLIT - 12.0, SPLIT + 1.0, PILOT_R)
        holes = shaft if holes is None else holes.union(shaft)
    return holes


def pocket_cutter():
    # Stays inside the rails so it cannot eat the screw laps.
    cutter = box(
        -POCKET_W / 2,
        POCKET_Y0,
        FLOOR,
        POCKET_W / 2,
        POCKET_Y0 + POCKET_L,
        BIN_H + 10,
    )
    try:
        cutter = cutter.edges("|Z").fillet(10)
    except Exception as exc:
        print("pocket fillet skipped:", exc)
    return cutter


def cooler_bay(window):
    y_end = J1 + LAP
    parts = [
        box(-OW / 2, BACK, 0, OW / 2, Y_WIN0 + 2, FLOOR),
        box(-OW / 2, BACK, 0, OW / 2, WALL, BIN_H),
        rails(BACK, Y_CURVE1, 0, BIN_H),
        rails(Y_WIN0, J1, 0, RAIL_H),
        rails(J1, y_end, 0, SPLIT - GAP),
    ]
    body = fuse(parts)
    body = body.cut(pocket_cutter())
    body = body.cut(window)
    body = body.cut(curve_cutter())
    # Small drain in the back wall, like the photo. Not a big notch.
    body = body.cut(cyl_z(0, WALL * 0.55, BIN_H * 0.55, BIN_H * 0.55 + 8, 3.2))
    body = body.cut(cyl_z(0, 78, -1, FLOOR + 1, 3.0))
    body = body.cut(pilots([(x, y) for x in rail_xs() for y in screw_ys(J1)]))
    try:
        body = body.edges("|Z").fillet(2.4)
    except Exception as exc:
        print("bay corner fillet skipped:", exc)
    return body


def center_rail(side):
    """One bridge rail. side is -1 for the left rail, +1 for the right.
    Same laps and screw holes as the old one-piece bridge.
    """
    if side < 0:
        span = (-OW / 2, -OW / 2 + RAIL_T)
        x = rail_xs()[0]
    else:
        span = (OW / 2 - RAIL_T, OW / 2)
        x = rail_xs()[1]
    x0, x1 = span
    parts = [
        box(x0, J1, SPLIT + GAP, x1, J1 + LAP, RAIL_H),
        box(x0, J1 + LAP, 0, x1, J2, RAIL_H),
        box(x0, J2, 0, x1, J2 + LAP, SPLIT - GAP),
    ]
    body = fuse(parts)
    body = body.cut(make_window())
    rear = [(x, y) for y in screw_ys(J1)]
    front = [(x, y) for y in screw_ys(J2)]
    body = body.cut(clearance_and_counterbore(rear, RAIL_H))
    body = body.cut(pilots(front))
    return body


def cup_shell():
    y0 = CUP_Y0
    r = 36.0
    main = box(-OW / 2, y0, 0, OW / 2, NOSE - r, CUP_H)
    mid = box(-OW / 2 + r, y0, 0, OW / 2 - r, NOSE, CUP_H)
    c1 = cyl_z(-OW / 2 + r, NOSE - r, 0, CUP_H, r)
    c2 = cyl_z(OW / 2 - r, NOSE - r, 0, CUP_H, r)
    # The pod cheeks bulge a little past the rails, like the photo.
    cheek = 8.0
    bulge = box(-OW / 2 - cheek, y0 + 8, 0, OW / 2 + cheek, NOSE - r - 6, CUP_H - 6)
    try:
        bulge = bulge.edges("|Z").fillet(16)
    except Exception as exc:
        print("bulge fillet skipped:", exc)
    return fuse([main, mid, c1, c2, bulge])


def cup_pod():
    cap = rails(J2, J2 + LAP, SPLIT + GAP, RAIL_H)
    body = fuse([cap, cup_shell()])

    # Deep wells. Floors stay 5 mm thick.
    body = body.cut(cyl_z(BIG_C[0], BIG_C[1], 5.0, CUP_H + 2, BIG_R))
    body = body.cut(cyl_z(SML_C[0], SML_C[1], 5.0, CUP_H + 2, SML_R))
    body = body.cut(cyl_z(BIG_C[0], BIG_C[1], -1, 3.2, 2.4))
    body = body.cut(cyl_z(SML_C[0], SML_C[1], -1, 3.2, 2.4))

    # Center cubby. Deep enough to swallow a pack, wide enough for a lighter next to it.
    cubby = box(CUBBY_X0, CUBBY_Y0, CUBBY_FLOOR, CUBBY_X1, CUBBY_Y1, CUP_H + 2)
    try:
        cubby = cubby.edges("|Z").fillet(6)
    except Exception as exc:
        print("cubby fillet skipped:", exc)
    body = body.cut(cubby)

    pts = [(x, y) for x in rail_xs() for y in screw_ys(J2)]
    body = body.cut(clearance_and_counterbore(pts, RAIL_H))
    return body


def seat_hook():
    """Curved beak on the right rear corner. Two screws up into the bay rail."""
    flange = box(OW / 2 - RAIL_T - 2, 18, -8, OW / 2 + 0.2, 74, 0)
    outer = (
        cq.Workplane("XZ")
        .center(OW / 2 - 2, 6)
        .circle(34)
        .extrude(40)
        .translate((0, 26, 0))
    )
    inner = (
        cq.Workplane("XZ")
        .center(OW / 2 - 2, 6)
        .circle(22)
        .extrude(46)
        .translate((0, 23, 0))
    )
    horn = outer.cut(inner)
    keep = box(OW / 2 - 8, 24, -28, OW / 2 + 36, 70, 16)
    body = flange.union(horn.intersect(keep))
    for y in (36.0, 58.0):
        x = OW / 2 - RAIL_T / 2
        body = body.cut(cyl_z(x, y, -12, 1, CLR_R))
        body = body.cut(cyl_z(x, y, -12, -8 + CB_D, CB_R))
    return body


def hook_screw_points():
    x = OW / 2 - RAIL_T / 2
    return [(x, 36.0), (x, 58.0)]


def hook_pilots_in_bay(bay):
    for x, y in hook_screw_points():
        bay = bay.cut(cyl_z(x, y, -1, FLOOR - 0.4, PILOT_R))
    return bay


def bbox(shape):
    b = shape.val().BoundingBox()
    return b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax


def export_stl(shape, path):
    cq.exporters.export(shape, path, tolerance=0.16, angularTolerance=0.3)


def render(shapes, path, azim, elev):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    polys = []
    for shape in shapes:
        verts, tris = shape.val().tessellate(1.8)
        v = np.array([(p.x, p.y, p.z) for p in verts])
        polys.append(v[np.array(tris)])
    faces = np.concatenate(polys, axis=0)
    fig = plt.figure(figsize=(8, 10), facecolor="white")
    ax = fig.add_subplot(111, projection="3d", facecolor="white")
    coll = Poly3DCollection(
        faces, alpha=1, facecolor="#2c2c2c", edgecolor="#1a1a1a", linewidths=0.03
    )
    ax.add_collection3d(coll)
    mins = faces.reshape(-1, 3).min(axis=0)
    maxs = faces.reshape(-1, 3).max(axis=0)
    center = (mins + maxs) / 2
    span = (maxs - mins).max() / 2
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span * 0.72, center[2] + span * 0.72)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    print(
        "cooler {:.2f} x {:.2f} in, pocket {:.1f} x {:.1f} mm, rail {:.1f} mm".format(
            COOLER_L / IN, COOLER_W / IN, POCKET_L, POCKET_W, RAIL_T
        )
    )
    print("overall {:.1f} x {:.1f} mm".format(NOSE, OW))
    window = make_window()
    print("bay...")
    bay = hook_pilots_in_bay(cooler_bay(window))
    print("bridge...")
    left = center_rail(-1)
    right = center_rail(1)
    print("cups...")
    pod = cup_pod()
    print("hook...")
    hook = seat_hook()
    parts = {
        "01_cooler_bay": bay,
        "02a_bridge_left": left,
        "02b_bridge_right": right,
        "03_cup_pod": pod,
        "04_seat_hook": hook,
    }
    for name, shape in parts.items():
        bb = bbox(shape)
        print(
            f"  {name:18} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:5.1f} mm"
        )

    folder = os.path.join(OUT, "stl", "h2c")
    os.makedirs(folder, exist_ok=True)
    for old in os.listdir(folder):
        os.remove(os.path.join(folder, old))
    for name, shape in parts.items():
        bb = bbox(shape)
        dx, dy = bb[3] - bb[0], bb[4] - bb[1]
        if max(dx, dy) > BED_H2C_X and min(dx, dy) > BED_H2C_Y:
            raise SystemExit(f"{name} is {dx:.0f}x{dy:.0f}, does not fit the H2C")
        if dx > BED_H2C_X and dy > BED_H2C_X:
            raise SystemExit(f"{name} is {dx:.0f}x{dy:.0f}, does not fit the H2C")
        if dx > BED_H2C_Y or dy > BED_H2C_Y:
            raise SystemExit(f"{name} is {dx:.0f}x{dy:.0f}, does not fit the H2C")
        export_stl(shape, os.path.join(folder, f"{name}.stl"))
        print(f"  wrote h2c/{name}.stl")

    print("rendering...")
    shapes = [bay, left, right, pod, hook]
    render(shapes, os.path.join(OUT, "preview_iso.png"), azim=118, elev=28)
    render(shapes, os.path.join(OUT, "preview_top.png"), azim=-90, elev=90)
    render(shapes, os.path.join(OUT, "preview_side.png"), azim=0, elev=6)
    print("done")


if __name__ == "__main__":
    main()
