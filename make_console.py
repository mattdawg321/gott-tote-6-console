#!/usr/bin/env python3
"""Original Gott Tote 6 lunch console.

Pocket is sized from published model-1806 outside dimensions so the cooler
drops in. Largest explicit listings are 11 in long x 8 in wide. The pocket
adds 5 mm per side on top of that.

Not a copy of any commercial tray. No third-party names or part numbers.
"""

from __future__ import annotations

import os

import cadquery as cq

OUT = os.path.dirname(os.path.abspath(__file__))
IN = 25.4

# --- fit (millimetres) -------------------------------------------------------
# 11.0 x 8.0 in outside, plus 5 mm clearance on every side.
POCKET_L = 11.0 * IN + 10.0  # 289.4  along the console
POCKET_W = 8.0 * IN + 10.0  # 213.2  across the console
POCKET_CORNER = 16.0

WALL = 5.5
FLOOR = 5.0
WALL_H = 76.0  # grabs the lower ~3 in of a 9 in cooler

CUP_ID = 73.0  # 12 oz can is ~66 mm
CUP_DEPTH = 48.0
CUP_GAP = 18.0  # space between the two bores

# Bifold-style wallet, centered between the cans (long side across).
WALLET_L = 112.0
WALLET_W = 78.0
WALLET_D = 18.0

BRIDGE_L = 132.0
BRIDGE_INSET = 14.0  # narrower than the bay, each side
POD_L = 208.0
LAP = 14.0
GAP = 0.3  # clearance between mating faces

OW = POCKET_W + 2 * WALL  # outer width
BAY_L = POCKET_L + 2 * WALL

BED_256 = 248.0
BED_220 = 212.0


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


def rounded_rect_cut(w, length, z0, z1, radius, cx=0.0, cy=0.0):
    cutter = (
        cq.Workplane("XY")
        .center(cx, cy)
        .rect(w, length)
        .extrude(z1 - z0)
        .translate((0, 0, z0))
    )
    return cutter.edges("|Z").fillet(radius)


def screw_holes(points, z0, z1, counterbore_from_top=True):
    """M4 clearance (4.4) with an 8.4 counterbore 2.6 deep."""
    holes = None
    for x, y in points:
        shaft = cyl_z(x, y, z0 - 1, z1 + 1, 2.2)
        if counterbore_from_top:
            head = cyl_z(x, y, z1 - 2.6, z1 + 1, 4.2)
            shaft = shaft.union(head)
        holes = shaft if holes is None else holes.union(shaft)
    return holes


def fuse(parts):
    acc = parts[0]
    for p in parts[1:]:
        acc = acc.union(p)
    return acc


def bay_rear():
    """Back half of the cooler bay, including the back wall and a floor lap."""
    y1 = BAY_L / 2 + LAP / 2
    body = box(-OW / 2, 0, 0, OW / 2, y1, WALL_H)
    pocket = rounded_rect_cut(
        POCKET_W, POCKET_L, FLOOR, WALL_H + 2, POCKET_CORNER, 0, BAY_L / 2
    )
    body = body.cut(pocket)
    # Floor lap sticks into the front half. Front half's floor is relieved.
    lap = box(-OW / 2 + WALL, BAY_L / 2 - GAP, 0, OW / 2 - WALL, y1, FLOOR - GAP)
    body = body.union(lap)
    # Finger scoops in the long walls so the cooler can be lifted out.
    scoop = (
        cq.Workplane("XZ")
        .center(0, WALL_H)
        .circle(15)
        .extrude(40, both=True)
        .translate((0, BAY_L * 0.42, 0))
    )
    body = body.cut(scoop)
    ys = [28, 58, 92]
    # Joint screws land in the floor lap, inset from the walls. Heads finish
    # flush with the floor the cooler sits on (cut again from main).
    _ = ys
    # Bolt pattern shared with the skirt, through the back wall.
    skirt_holes = None
    for x in (-70, 0, 70):
        h = (
            cq.Workplane("XZ")
            .center(x, 42)
            .circle(2.2)
            .extrude(WALL + 8, both=True)
            .translate((0, WALL / 2, 0))
        )
        skirt_holes = h if skirt_holes is None else skirt_holes.union(h)
    body = body.cut(skirt_holes)
    return body


def bay_front():
    y0 = BAY_L / 2 - LAP / 2
    body = box(-OW / 2, y0, 0, OW / 2, BAY_L, WALL_H)
    pocket = rounded_rect_cut(
        POCKET_W, POCKET_L, FLOOR, WALL_H + 2, POCKET_CORNER, 0, BAY_L / 2
    )
    body = body.cut(pocket)
    # Relieve the floor where the rear lap lives, so the two floors stack.
    relief = box(
        -OW / 2 + WALL - 0.2,
        y0 - 0.2,
        -1,
        OW / 2 - WALL + 0.2,
        BAY_L / 2 + GAP,
        FLOOR,
    )
    body = body.cut(relief)
    # Apron the front half sits on continues under the bridge.
    return body


def bridge():
    """Low spine between the cooler bay and the cup pod. Hand hole in the middle."""
    w = OW - 2 * BRIDGE_INSET
    y0 = BAY_L - LAP
    y1 = BAY_L + BRIDGE_L
    deck_h = 26.0
    body = box(-w / 2, y0, 0, w / 2, y1, deck_h)
    # Sit on the bay apron: cut a pocket so we don't collide with the bay wall.
    # The bay occupies y <= BAY_L. Overlap y in [BAY_L-LAP, BAY_L] is the lap,
    # and this piece only keeps a cap above the bay floor there.
    occupy = box(-w / 2 - 1, y0 - 1, -1, w / 2 + 1, BAY_L - GAP, FLOOR)
    body = body.cut(occupy)
    # Hand hole
    hole_y0 = BAY_L + 28
    hole_y1 = BAY_L + BRIDGE_L - 36
    hole = box(-w / 2 + 26, hole_y0, -1, w / 2 - 26, hole_y1, deck_h + 2)
    body = body.cut(hole)
    # Rails a little taller than the deck, matching the printed reference.
    rail_h = 36.0
    rail_w = 18.0
    rails = fuse(
        [
            box(-w / 2, y0, 0, -w / 2 + rail_w, y1, rail_h),
            box(w / 2 - rail_w, y0, 0, w / 2, y1, rail_h),
        ]
    )
    rails = rails.cut(occupy)
    body = body.union(rails)
    return body


def cup_pod():
    """Two can cups with a wallet tray centered in front of them."""
    y0 = BAY_L + BRIDGE_L - LAP
    y1 = y0 + POD_L
    h = CUP_DEPTH + 8.0
    body = box(-OW / 2, y0, 0, OW / 2, y1, h)
    # Don't collide with the bridge lap: bridge owns y < y0+LAP up to its height.
    occupy = box(-OW / 2 - 1, y0 - 1, -1, OW / 2 + 1, y0 + LAP - GAP, 26.0)
    body = body.cut(occupy)

    # Round the nose (front vertical edges).
    try:
        body = body.edges("|Z").edges(f">Y").fillet(22)
    except Exception:
        pass

    cup_y_min = y0 + LAP + 6 + CUP_ID / 2
    nose = y1 - WALL - 3
    wallet_y = nose - WALLET_W / 2
    cup_y = wallet_y - WALLET_W / 2 - 8 - CUP_ID / 2
    if cup_y < cup_y_min:
        raise SystemExit(
            "cup pod is too short for the cans and the wallet "
            f"(cup center {cup_y:.1f}, need {cup_y_min:.1f})"
        )
    spread = CUP_ID + CUP_GAP
    for sx in (-0.5, 0.5):
        body = body.cut(cyl_z(sx * spread, cup_y, h - CUP_DEPTH, h + 2, CUP_ID / 2))
        # Drain
        body = body.cut(cyl_z(sx * spread, cup_y, -1, h - CUP_DEPTH + 0.4, 3.0))

    tray = rounded_rect_cut(WALLET_L, WALLET_W, h - WALLET_D, h + 2, 6, 0, wallet_y)
    body = body.cut(tray)
    print(f"  wallet tray centered at y={wallet_y - y0:.0f} mm into the pod")
    return body


def skirt():
    """Vertical back plate. Bottom edge arcs up at the sides to sit a bench crown.
    Lowest point is flush with the bay floor so it doesn't rock on a flat surface.
    """
    thick = 8.0
    extra = 18.0
    width = OW + 2 * extra
    height = 70.0
    plate = box(-width / 2, -thick, 0, width / 2, 0, height)
    # Arc cut: center stays at z=0, sides rise ~16 mm.
    arc = (
        cq.Workplane("XZ")
        .center(0, -16)
        .circle(width / 2)
        .extrude(thick + 4, both=True)
        .translate((0, -thick / 2, 0))
    )
    # Keep material ABOVE the arc. Circle centered below z=0 means the
    # cut removes the bottom corners if we cut the outside of a higher circle.
    corner_cut = box(-width / 2 - 2, -thick - 2, -2, width / 2 + 2, 2, 16)
    # Subtract a shifted copy so only the lower corners go away.
    rise = (
        cq.Workplane("XY")
        .center(0, -thick / 2)
        .rect(width + 8, thick + 8)
        .extrude(20)
        .translate((0, 0, -2))
    )
    mask = (
        cq.Workplane("XZ")
        .center(0, 8)
        .circle(width * 0.62)
        .extrude(thick + 8, both=True)
        .translate((0, 0, 0))
    )
    corners = rise.cut(mask)
    plate = plate.cut(corners)
    # Bolt holes into the bay's back wall. Heads on the outside (-Y).
    pts = [(-70, 0), (0, 0), (70, 0)]
    # Holes along Y, so build them as Y cylinders. screw_holes() is Z.
    # Redo as horizontal holes through the plate, centered at z=40.
    holes = None
    for x, _ in pts:
        h = (
            cq.Workplane("XZ")
            .center(x, 42)
            .circle(2.2)
            .extrude(thick + 6, both=True)
        )
        cb = (
            cq.Workplane("XZ")
            .center(x, 42)
            .circle(4.2)
            .extrude(2.8)
            .translate((0, -thick - 0.2, 0))
        )
        holes = h.union(cb) if holes is None else holes.union(h).union(cb)
    plate = plate.cut(holes)
    return plate


def seatbelt_tab():
    """Small ear on the left side, for a belt to keep it on a bench seat."""
    y = BAY_L - 36
    ear = box(-OW / 2 - 22, y, 18, -OW / 2 + 2, y + 22, 28)
    ear = ear.cut(cyl_z(-OW / 2 - 12, y + 11, 16, 30, 4.1))
    try:
        ear = ear.edges("|Z").fillet(3)
    except Exception:
        pass
    return ear


def add_joint_screws(bay_f, bridge_part, pod):
    """Vertical M4 holes through the lap joints. Counterbore on the upper piece."""
    bay_pts = [
        (-OW / 2 + WALL / 2, BAY_L / 2),
        (OW / 2 - WALL / 2, BAY_L / 2),
        (-55, BAY_L / 2),
        (55, BAY_L / 2),
    ]
    # Side-wall screws are in the wall, floor screws in the lap.
    bay_r_pts_floor = [(-55, BAY_L / 2), (55, BAY_L / 2)]
    bay_f = bay_f.cut(screw_holes(bay_r_pts_floor, -1, FLOOR))

    w = OW - 2 * BRIDGE_INSET
    bay_bridge_y = BAY_L - LAP / 2
    bb_pts = [(-w / 2 + 12, bay_bridge_y), (w / 2 - 12, bay_bridge_y),
              (-40, bay_bridge_y), (40, bay_bridge_y)]
    bridge_part = bridge_part.cut(screw_holes(bb_pts, -1, 26.0))

    pod_y = BAY_L + BRIDGE_L - LAP / 2
    pod_h = CUP_DEPTH + 8.0
    pod_pts = [(-w / 2 + 12, pod_y), (w / 2 - 12, pod_y), (-40, pod_y), (40, pod_y)]
    pod = pod.cut(screw_holes(pod_pts, 20, pod_h))
    bridge_part = bridge_part.cut(
        screw_holes(pod_pts, -1, 26.0, counterbore_from_top=False)
    )
    return bay_f, bridge_part, pod, bay_pts + bb_pts + pod_pts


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
    """Split into left/right with a floor lap so each half fits a narrower bed."""
    bb = shape.val().BoundingBox()
    pad = 20
    # Left keeps x<=0 (full height) and the bottom skin out to +reach.
    left_block = box(bb.xmin - pad, bb.ymin - pad, bb.zmin - pad,
                     reach, bb.ymax + pad, bb.zmax + pad)
    left = shape.intersect(left_block)
    # Remove the TOP of the overlap (x>0, z>z_split) so only the skin laps.
    top_overlap = box(-0.01, bb.ymin - pad, z_split,
                      reach + pad, bb.ymax + pad, bb.zmax + pad)
    left = left.cut(top_overlap)

    right_block = box(-reach, bb.ymin - pad, bb.zmin - pad,
                      bb.xmax + pad, bb.ymax + pad, bb.zmax + pad)
    right = shape.intersect(right_block)
    bot_overlap = box(-reach - pad, bb.ymin - pad, bb.zmin - pad,
                      0.01, bb.ymax + pad, z_split)
    right = right.cut(bot_overlap)

    # Screws through the lap, on the centerline, every ~70 mm of length.
    y = bb.ymin + 25
    pts = []
    while y < bb.ymax - 20:
        pts.append((0.0, y))
        y += 70
    if len(pts) < 2:
        pts = [(0.0, (bb.ymin + bb.ymax) / 2)]
    right = right.cut(screw_holes(pts, bb.zmin - 1, bb.zmax + 1))
    left = left.cut(screw_holes(pts, bb.zmin - 1, z_split + 1, counterbore_from_top=False))
    return left, right, len(pts)


def export_stl(shape, path):
    cq.exporters.export(shape, path, tolerance=0.12, angularTolerance=0.25)


def render(shapes, path, azim, elev):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    polys = []
    for shape in shapes:
        verts, tris = shape.val().tessellate(1.4)
        v = np.array([(p.x, p.y, p.z) for p in verts])
        polys.append(v[np.array(tris)])
    faces = np.concatenate(polys, axis=0)
    fig = plt.figure(figsize=(10, 7.2), facecolor="#f4f1ea")
    ax = fig.add_subplot(111, projection="3d", facecolor="#f4f1ea")
    coll = Poly3DCollection(
        faces, alpha=1, facecolor="#2c2c2c", edgecolor="#1a1a1a", linewidths=0.04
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
    fig.savefig(path, dpi=140)
    plt.close(fig)


def main():
    print("pocket inner  {:.1f} x {:.1f} mm  ({:.2f} x {:.2f} in)".format(
        POCKET_L, POCKET_W, POCKET_L / IN, POCKET_W / IN
    ))
    print("outer width   {:.1f} mm ({:.2f} in)".format(OW, OW / IN))
    print("bay length    {:.1f} mm ({:.2f} in)".format(BAY_L, BAY_L / IN))
    assert POCKET_L > 11.0 * IN
    assert POCKET_W > 8.0 * IN

    print("building bay...")
    rear = bay_rear()
    front = bay_front()
    print("building bridge and pod...")
    br = bridge()
    pod = cup_pod()
    front, br, pod, joint_pts = add_joint_screws(front, br, pod)
    # Rear half also needs the centerline floor holes (nuts side, no counterbore).
    floor_pts = [(-78, BAY_L / 2), (-28, BAY_L / 2), (28, BAY_L / 2), (78, BAY_L / 2)]
    # Heads flush with the pocket floor, not up at the top of the walls.
    front = front.cut(screw_holes(floor_pts, -1, FLOOR))
    rear = rear.cut(screw_holes(floor_pts, -1, FLOOR, counterbore_from_top=False))
    print("building skirt and tab...")
    sk = skirt()
    tab = seatbelt_tab()
    front = front.union(tab)

    parts = {
        "01_bay_rear": rear,
        "02_bay_front": front,
        "03_bridge": br,
        "04_cup_pod": pod,
        "05_skirt": sk,
    }

    for name, shape in parts.items():
        xl, yl = xlen(shape), ylen(shape)
        print(f"  {name:16}  {xl:6.1f} x {yl:6.1f} mm")

    stl_root = os.path.join(OUT, "stl")
    os.makedirs(stl_root, exist_ok=True)

    screw_count = {"256": 0, "220": 0}

    for bed, label in ((BED_256, "bed-250mm"), (BED_220, "bed-220mm")):
        folder = os.path.join(stl_root, label)
        os.makedirs(folder, exist_ok=True)
        n_screws = 0
        for name, shape in parts.items():
            if xlen(shape) <= bed and ylen(shape) <= bed:
                export_stl(shape, os.path.join(folder, f"{name}.stl"))
                print(f"  wrote {label}/{name}.stl")
            else:
                left, right, extra = shiplap_x(shape)
                export_stl(left, os.path.join(folder, f"{name}_left.stl"))
                export_stl(right, os.path.join(folder, f"{name}_right.stl"))
                n_screws += extra
                print(f"  wrote {label}/{name}_left/right.stl  (+{extra} splice screws)")
        # Joint screws that exist on every bed: 4 bay + 4 bridge + 4 pod + 3 skirt.
        n_screws += 4 + 4 + 4 + 3
        screw_count[label] = n_screws
        print(f"  {label} M4 screws: {n_screws}")

    print("rendering...")
    render(
        [rear, front, br, pod, sk],
        os.path.join(OUT, "preview_iso.png"),
        azim=-62,
        elev=26,
    )
    render(
        [rear, front, br, pod, sk],
        os.path.join(OUT, "preview_top.png"),
        azim=-90,
        elev=88,
    )
    print("done")
    print("SCREWS", screw_count)


if __name__ == "__main__":
    main()
