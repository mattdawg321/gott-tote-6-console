#!/usr/bin/env python3
"""Gott Tote 6 bench console.

Matched to the bolted tray in the photos: tall cooler bin, low center
rails with a hand hole, two drink wells and a litter bin up front, and a
curved seat hook under the back. The pieces bolt together in the middle.

Original geometry. No third-party names, logos, or part numbers.
"""

from __future__ import annotations

import os

import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
IN = 25.4

# 9.25 in wide, same as the tray in the photos. A little longer than 15.75 in
# so a 10.5 in cooler still has floor under the nose.
OW = 9.25 * IN  # 234.95
NOSE = 410.0

WALL = 8.0
FLOOR = 6.0
RAIL_H = 30.0
R_CURVE = 58.0
BIN_H = RAIL_H + R_CURVE  # 88 mm, about 3.5 in of grab
RAIL_T = 36.0
CUP_H = 62.0

POCKET_W = OW - 2 * WALL  # 218.95 mm, 8.62 in
POCKET_L = 270.0  # 10.63 in

Y_WIN0 = 100.0
Y_WIN1 = 228.0
Y_CURVE0 = 108.0
Y_CURVE1 = Y_CURVE0 + R_CURVE  # 166
J1 = 176.0
J2 = 230.0
LAP = 34.0
SPLIT = 14.0
GAP = 0.35

# #8-32. Twelve 1 in screws on the rails, two 3/4 in screws on the hook.
CLR_R = 2.35
PILOT_R = 1.75
CB_R = 4.9
CB_D = 2.6

BED_250 = 248.0
BED_220 = 210.0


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
    return [joint + 8.0, joint + 17.0, joint + 26.0]


def rails(y0, y1, z0, z1):
    left = box(-OW / 2, y0, z0, -OW / 2 + RAIL_T, y1, z1)
    right = box(OW / 2 - RAIL_T, y0, z0, OW / 2, y1, z1)
    return left.union(right)


def make_window():
    x0 = -OW / 2 + RAIL_T
    x1 = OW / 2 - RAIL_T
    block = box(x0, Y_WIN0, -2, x1, Y_WIN1, BIN_H)
    try:
        block = block.edges("|Z").fillet(16)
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


def bin_walls(y0, y1, z1):
    left = box(-OW / 2, y0, 0, -OW / 2 + WALL, y1, z1)
    right = box(OW / 2 - WALL, y0, 0, OW / 2, y1, z1)
    return left.union(right)


def pocket_cutter():
    cutter = box(
        -POCKET_W / 2, WALL, FLOOR, POCKET_W / 2, WALL + POCKET_L, BIN_H + 8
    )
    try:
        cutter = cutter.edges("|Z").fillet(14)
    except Exception as exc:
        print("pocket fillet skipped:", exc)
    return cutter


def back_notch():
    return cyl_z(0, WALL * 0.2, BIN_H - 20, BIN_H + 6, 18)


def cooler_bay(window):
    y_end = J1 + LAP
    parts = [
        box(-OW / 2, 0, 0, OW / 2, Y_WIN0, FLOOR),
        box(-OW / 2, 0, 0, OW / 2, WALL, BIN_H),
        bin_walls(0, Y_CURVE1, BIN_H),
        rails(Y_WIN0, J1, 0, RAIL_H),
        rails(J1, y_end, 0, SPLIT - GAP),
    ]
    body = fuse(parts)
    body = body.cut(pocket_cutter())
    body = body.cut(window)
    body = body.cut(curve_cutter())
    body = body.cut(back_notch())
    body = body.cut(cyl_z(0, 70, -1, FLOOR + 1, 3.0))
    body = body.cut(pilots([(x, y) for x in rail_xs() for y in screw_ys(J1)]))
    return body


def center_bridge(window):
    parts = [
        rails(J1, J1 + LAP, SPLIT + GAP, RAIL_H),
        rails(J1 + LAP, J2, 0, RAIL_H),
        rails(J2, J2 + LAP, 0, SPLIT - GAP),
    ]
    body = fuse(parts)
    body = body.cut(window)
    rear_pts = [(x, y) for x in rail_xs() for y in screw_ys(J1)]
    front_pts = [(x, y) for x in rail_xs() for y in screw_ys(J2)]
    body = body.cut(clearance_and_counterbore(rear_pts, RAIL_H))
    body = body.cut(pilots(front_pts))
    return body


def cup_shell():
    y0 = J2 + LAP
    r = 34.0
    main = box(-OW / 2, y0, 0, OW / 2, NOSE - r, CUP_H)
    mid = box(-OW / 2 + r, y0, 0, OW / 2 - r, NOSE, CUP_H)
    c1 = cyl_z(-OW / 2 + r, NOSE - r, 0, CUP_H, r)
    c2 = cyl_z(OW / 2 - r, NOSE - r, 0, CUP_H, r)
    return fuse([main, mid, c1, c2])


def round_pod_shoulder(body):
    y0 = J2 + LAP
    radius = CUP_H - RAIL_H
    for sign in (-1, 1):
        outer = sign * OW / 2
        inner = sign * (OW / 2 - WALL - 4)
        xa, xb = (inner, outer) if inner < outer else (outer, inner)
        corner = box(xa - 0.4, y0 - 0.4, RAIL_H, xb + 0.4, y0 + radius + 1, CUP_H + 3)
        disk = (
            cq.Workplane("YZ")
            .center(y0 + radius, RAIL_H)
            .circle(radius)
            .extrude(OW + 20, both=True)
        )
        filler = disk.intersect(
            box(xa - 1, y0 - 1, RAIL_H - 1, xb + 1, y0 + radius + 1, CUP_H + 3)
        )
        body = body.cut(corner).union(filler)
    return body


def cup_pod():
    cap = rails(J2, J2 + LAP, SPLIT + GAP, RAIL_H)
    deck = box(-OW / 2, J2 + LAP, 0, OW / 2, 312, FLOOR + 4)
    body = fuse([cap, deck, cup_shell()])

    litter = box(-52, 292, CUP_H - 18, 52, 352, CUP_H + 2)
    try:
        litter = litter.edges("|Z").fillet(10)
    except Exception as exc:
        print("litter fillet skipped:", exc)
    body = body.cut(litter)

    body = body.cut(cyl_z(-58, 352, CUP_H - 52, CUP_H + 2, 40))
    body = body.cut(cyl_z(66, 352, CUP_H - 50, CUP_H + 2, 33))
    saddle = box(-20, 332, CUP_H - 16, 36, 372, CUP_H + 2)
    try:
        saddle = saddle.edges("|Z").fillet(8)
    except Exception as exc:
        print("saddle fillet skipped:", exc)
    body = body.cut(saddle)

    body = body.cut(cyl_z(-58, 352, -1, 4, 2.5))
    body = body.cut(cyl_z(66, 352, -1, 4, 2.5))
    body = body.cut(box(-OW / 2 - 1, 330, 24, -OW / 2 + 5, 372, 36))

    pts = [(x, y) for x in rail_xs() for y in screw_ys(J2)]
    body = body.cut(clearance_and_counterbore(pts, RAIL_H))
    return round_pod_shoulder(body)


def hook_screw_xs():
    return (-OW / 2 + WALL / 2, OW / 2 - WALL / 2)


def seat_hook():
    flange = box(-OW / 2, 16, -10, OW / 2, 78, 0)
    outer = (
        cq.Workplane("YZ")
        .center(20, -10)
        .circle(50)
        .extrude(OW)
        .translate((-OW / 2, 0, 0))
    )
    inner = (
        cq.Workplane("YZ")
        .center(20, -10)
        .circle(34)
        .extrude(OW + 4)
        .translate((-OW / 2 - 2, 0, 0))
    )
    horn = outer.cut(inner)
    keep = box(-OW / 2 - 2, 20 - 58, -10 - 58, OW / 2 + 2, 22, -8)
    body = flange.union(horn.intersect(keep))
    for x in hook_screw_xs():
        body = body.cut(cyl_z(x, 46, -12, 1, CLR_R))
        body = body.cut(cyl_z(x, 46, -12, -10 + CB_D, CB_R))
    return body


def hook_pilots_in_bay(bay):
    for x in hook_screw_xs():
        bay = bay.cut(cyl_z(x, 46, -1, FLOOR - 0.4, PILOT_R))
    return bay


def bbox(shape):
    b = shape.val().BoundingBox()
    return b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax


def xlen(shape):
    b = shape.val().BoundingBox()
    return b.xmax - b.xmin


def ylen(shape):
    b = shape.val().BoundingBox()
    return b.ymax - b.ymin


def shiplap_x(shape, z_split=4.0, reach=10.0):
    bb = shape.val().BoundingBox()
    pad = 30
    left = shape.intersect(
        box(bb.xmin - pad, bb.ymin - pad, bb.zmin - pad, reach, bb.ymax + pad, bb.zmax + pad)
    )
    left = left.cut(
        box(-0.01, bb.ymin - pad, z_split, reach + pad, bb.ymax + pad, bb.zmax + pad)
    )
    right = shape.intersect(
        box(-reach, bb.ymin - pad, bb.zmin - pad, bb.xmax + pad, bb.ymax + pad, bb.zmax + pad)
    )
    right = right.cut(
        box(-reach - pad, bb.ymin - pad, bb.zmin - pad, 0.01, bb.ymax + pad, z_split)
    )

    y = bb.ymin + 28
    pts = []
    while y < bb.ymax - 22:
        pts.append((0.0, y))
        y += 74
    if len(pts) < 2:
        pts = [(0.0, (bb.ymin + bb.ymax) / 2)]
    holes = None
    pilot_h = None
    for x, yy in pts:
        shaft = cyl_z(x, yy, bb.zmin - 1, bb.zmax + 1, CLR_R).union(
            cyl_z(x, yy, bb.zmax - CB_D, bb.zmax + 1, CB_R)
        )
        holes = shaft if holes is None else holes.union(shaft)
        pilot = cyl_z(x, yy, bb.zmin - 1, z_split + 1, PILOT_R)
        pilot_h = pilot if pilot_h is None else pilot_h.union(pilot)
    return left.cut(pilot_h), right.cut(holes), len(pts)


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
        verts, tris = shape.val().tessellate(1.6)
        v = np.array([(p.x, p.y, p.z) for p in verts])
        polys.append(v[np.array(tris)])
    faces = np.concatenate(polys, axis=0)
    fig = plt.figure(figsize=(10, 7.2), facecolor="#f4f1ea")
    ax = fig.add_subplot(111, projection="3d", facecolor="#f4f1ea")
    coll = Poly3DCollection(
        faces, alpha=1, facecolor="#2a2a2a", edgecolor="#161616", linewidths=0.04
    )
    ax.add_collection3d(coll)
    mins = faces.reshape(-1, 3).min(axis=0)
    maxs = faces.reshape(-1, 3).max(axis=0)
    center = (mins + maxs) / 2
    span = (maxs - mins).max() / 2
    ax.set_xlim(center[0] - span, center[0] + span)
    ax.set_ylim(center[1] - span, center[1] + span)
    ax.set_zlim(center[2] - span, center[2] + span)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    print(
        "pocket {:.1f} x {:.1f} mm ({:.2f} x {:.2f} in)".format(
            POCKET_L, POCKET_W, POCKET_L / IN, POCKET_W / IN
        )
    )
    print(
        "overall {:.1f} x {:.1f} mm ({:.2f} x {:.2f} in)".format(NOSE, OW, NOSE / IN, OW / IN)
    )
    window = make_window()
    print("bay...")
    bay = hook_pilots_in_bay(cooler_bay(window))
    print("bridge...")
    bridge = center_bridge(window)
    print("cups...")
    pod = cup_pod()
    print("hook...")
    hook = seat_hook()

    parts = {
        "01_cooler_bay": bay,
        "02_center_bridge": bridge,
        "03_cup_pod": pod,
        "04_seat_hook": hook,
    }
    for name, shape in parts.items():
        bb = bbox(shape)
        print(
            f"  {name:18} {bb[3]-bb[0]:6.1f} x {bb[4]-bb[1]:6.1f} x {bb[5]-bb[2]:5.1f} mm"
        )

    stl_root = os.path.join(OUT, "stl")
    os.makedirs(stl_root, exist_ok=True)
    for bed, label in ((BED_250, "bed-250mm"), (BED_220, "bed-220mm")):
        folder = os.path.join(stl_root, label)
        os.makedirs(folder, exist_ok=True)
        for old in os.listdir(folder):
            os.remove(os.path.join(folder, old))
        extras = 0
        for name, shape in parts.items():
            if xlen(shape) <= bed and ylen(shape) <= bed:
                export_stl(shape, os.path.join(folder, f"{name}.stl"))
                print(f"  wrote {label}/{name}.stl")
            else:
                left, right, n = shiplap_x(shape)
                export_stl(left, os.path.join(folder, f"{name}_left.stl"))
                export_stl(right, os.path.join(folder, f"{name}_right.stl"))
                extras += n
                print(f"  wrote {label}/{name} left/right (+{n})")
        print(f"  {label}: 12 rail screws + 2 hook screws + {extras} splice screws")

    print("rendering...")
    shapes = [bay, bridge, pod, hook]
    render(shapes, os.path.join(OUT, "preview_iso.png"), azim=-58, elev=24)
    render(shapes, os.path.join(OUT, "preview_top.png"), azim=-90, elev=88)
    render(shapes, os.path.join(OUT, "preview_side.png"), azim=0, elev=8)
    print("done")


if __name__ == "__main__":
    main()
