"""Generate STL files for the printed linkage parts (one set per wing, print 4 of each).

Pure Python, no dependencies: every part is built from straight extrusions of 2D outlines with
round holes. Units: mm. Run:  python make_parts.py   (writes the STL files next to this script)

Linkage (side view, hinge at 0,0, x into the wing, y up, table top y=0, 8 mm foam board):
  rod hole on the wing bracket  (26.7, -15.0)   -> 7 mm below the wing underside
  servo shaft                   (6.0, -21.4)    -> 26.6 mm above the base plate
  horn 33.5 mm, rod 26.9 mm, table top 48 mm above the base plate
"""
import math, os, struct

# ---------------- parameters ----------------
HOLE = 3.3            # M3 clearance hole for all pivots and bolts
# wing bracket
BR_HOLE_DEPTH = 7.0   # rod hole centre below the wing underside
BR_PLATE_T = 2.0
BR_TAB_T = 5.0        # tab thickness along the hinge direction
# servo horn extension
HORN_LEN = 33.5       # shaft centre to rod hole
DISC_D = 21.0         # pocket for the stock round disc horn (measured 20.57 mm, +0.43 mm)
DISC_POCKET = 2.4     # pocket depth (measured disc thickness 2.28 mm, +0.12 mm)
HORN_T = 5.0          # total thickness
# Extra rod holes on the horn extension, as offsets from HORN_LEN (negative = shorter crank).
# The +5 hole is longer than nominal: at full fold the nominal horn clears the table by only
# about 1 mm, so use it only with a reduced maximum servo angle.
HORN_EXTRA = (-5.0, -10.0, 5.0)
HORN_CENTER_HOLE = 9.2   # hole for the disc hub that screws onto the servo (measured 8.75 mm, +0.45 mm)
DISC_HOLE_R = 7.0     # radius of the outermost holes of the stock disc horn (measure yours)
SCREW_HOLE = 2.4      # clearance hole for the M2 screws that lock the extension to the disc
# connecting rod
ROD_LEN = 26.9        # hole to hole
ROD_T = 4.0
ROD_END_R = 4.0
ROD_ADJ = (-5.0, 5.0, 10.0)  # extra holes at the servo-horn end, as offsets from ROD_LEN
# servo mount (MG996R lying on its side, shaft parallel to the hinge)
SHAFT_H = 26.6        # shaft height above the base plate
SERVO_L, SERVO_W = 41.0, 20.6        # opening for the body (40.3 x 20 + clearance)
SHAFT_TO_BODY_CENTER = 10.35         # shaft is off-centre along the body length
TAB_HOLE_DX, TAB_HOLE_DY = 49.5, 10.0
WALL_T = 5.0
FLANGE_T = 4.0
TABLE_UNDERSIDE = 48.0 - 8.0         # the mount must stay below this


# ---------------- geometry helpers ----------------
def circle(cx, cy, r, n=48, cw=False):
    pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return pts[::-1] if cw else pts

def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def area(p):
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))

def ccw(p):
    return p if area(p) > 0 else p[::-1]

def hull(points):
    pts = sorted(set(points))
    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out
    lo, up = half(pts), half(pts[::-1])
    return lo[:-1] + up[:-1]

def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

def _edge_point(a, b, x):
    """Point on edge a-b at x, computed the same way for both edge directions."""
    lo, hi = (a, b) if (a[0], a[1]) < (b[0], b[1]) else (b, a)
    if x == lo[0]: return lo
    if x == hi[0]: return hi
    return (x, lo[1] + (hi[1] - lo[1]) * (x - lo[0]) / (hi[0] - lo[0]))

def extrude(outer, holes, z0, z1, xf):
    """Prism of a 2D outline with holes between z0 and z1, mapped to 3D by xf(u, v, w).
    Faces are split into vertical slabs (trapezoids), and the side walls are split at the same
    x positions, so the mesh is closed with no T-junctions."""
    rings = [ccw(outer)] + [ccw(h)[::-1] for h in holes]
    edges = [(r[i], r[(i + 1) % len(r)]) for r in rings for i in range(len(r))]
    xs = sorted(set(p[0] for r in rings for p in r))
    nodes = {x: set() for x in xs}
    for a, b in edges:
        x0, x1 = min(a[0], b[0]), max(a[0], b[0])
        for x in xs:
            if x0 <= x <= x1:
                if a[0] == b[0]:
                    nodes[x].update([a[1], b[1]])
                else:
                    nodes[x].add(_edge_point(a, b, x)[1])
    tris = []
    for x0, x1 in zip(xs, xs[1:]):
        span = [(a, b) for a, b in edges if min(a[0], b[0]) <= x0 and max(a[0], b[0]) >= x1 and a[0] != b[0]]
        xm = (x0 + x1) / 2
        span.sort(key=lambda e: _edge_point(*e, xm)[1])
        for k in range(0, len(span) - 1, 2):
            lo, hi = span[k], span[k + 1]
            yl0, yl1 = _edge_point(*lo, x0)[1], _edge_point(*lo, x1)[1]
            yh0, yh1 = _edge_point(*hi, x0)[1], _edge_point(*hi, x1)[1]
            right = sorted(y for y in nodes[x1] if yl1 <= y <= yh1)
            left = sorted((y for y in nodes[x0] if yl0 <= y <= yh0), reverse=True)
            ring = [(x1, y) for y in right] + [(x0, y) for y in left]
            ring = [p for i, p in enumerate(ring) if p != ring[i - 1]]
            cx = sum(p[0] for p in ring) / len(ring); cy = sum(p[1] for p in ring) / len(ring)
            for i in range(len(ring)):
                A, B = ring[i - 1], ring[i]
                tris.append((xf(cx, cy, z1), xf(*A, z1), xf(*B, z1)))
                tris.append((xf(cx, cy, z0), xf(*B, z0), xf(*A, z0)))
    for a, b in edges:
        lo_x, hi_x = min(a[0], b[0]), max(a[0], b[0])
        cuts = [x for x in xs if lo_x < x < hi_x]
        if a[0] > b[0]: cuts = cuts[::-1]
        pts = [a] + [_edge_point(a, b, x) for x in cuts] + [b]
        for p, q in zip(pts, pts[1:]):
            p0, q0, p1, q1 = xf(*p, z0), xf(*q, z0), xf(*p, z1), xf(*q, z1)
            tris.append((p0, q0, q1)); tris.append((p0, q1, p1))
    return tris

def write_stl(path, tris):
    with open(path, 'wb') as f:
        f.write(b'laundry-folding-robot part'.ljust(80, b' '))
        f.write(struct.pack('<I', len(tris)))
        for a, b, c in tris:
            u = [b[i] - a[i] for i in range(3)]; v = [c[i] - a[i] for i in range(3)]
            n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            l = math.sqrt(sum(x * x for x in n)) or 1
            f.write(struct.pack('<12fH', *[x / l for x in n], *a, *b, *c, 0))

XY = lambda u, v, w: (u, v, w)            # outline in XY, extruded along Z
XZ = lambda u, v, w: (u, -w, v)           # outline in XZ, extruded along Y (pass -t..0 for Y 0..t)
YZ = lambda u, v, w: (w, u, v)            # outline in YZ, extruded along X


# ---------------- parts ----------------
def wing_bracket():
    """Glued (and bolted) under the wing. Print plate-down: the bed side is the glue face.
    X = distance from the hinge line (mm), Y = along the hinge, Z = depth below the wing underside."""
    hx = 26.7
    plate = [(17, 0), (41, 0), (41, 16), (17, 16)]
    bolts = [circle(20.5, 11, HOLE / 2, 24), circle(37.5, 11, HOLE / 2, 24)]
    tris = extrude(plate, bolts, 0, BR_PLATE_T, XY)
    r = 4.5
    tab = [(hx - 7.5, BR_PLATE_T), (hx + 7.5, BR_PLATE_T), (hx + r, BR_HOLE_DEPTH)] + arc(hx, BR_HOLE_DEPTH, r, 0, 180, 24)[1:-1] + [(hx - r, BR_HOLE_DEPTH)]
    tris += extrude(tab, [circle(hx, BR_HOLE_DEPTH, HOLE / 2, 32)], -BR_TAB_T, 0, XZ)
    return tris

def counter_plate():
    """Goes on top of the wing, over the bracket plate, so the bolts do not pull through the foam."""
    return extrude([(0, 0), (24, 0), (24, 16), (0, 16)], [circle(3.5, 11, HOLE / 2, 24), circle(20.5, 11, HOLE / 2, 24)], 0, 2.0, XY)

def horn_extension():
    """Screws onto the stock round disc horn (disc sits in the pocket on the bed side)."""
    outline = hull(circle(0, 0, DISC_D / 2 + 2.0, 64) + circle(HORN_LEN + max(HORN_EXTRA), 0, 4.0, 32))   # 2 mm wall around the pocket
    # nominal rod hole plus the shorter-crank options; they are all inside the outline
    ends = [circle(HORN_LEN + d, 0, HOLE / 2, 32) for d in (0.0,) + tuple(HORN_EXTRA)]
    tris = extrude(outline, [circle(0, 0, DISC_D / 2, 64)] + ends, 0, DISC_POCKET, XY)
    screws = [circle(0, sgn * DISC_HOLE_R, SCREW_HOLE / 2, 24) for sgn in (1, -1)]
    tris += extrude(outline, [circle(0, 0, HORN_CENTER_HOLE / 2, 48)] + ends + screws, DISC_POCKET, HORN_T, XY)
    return tris

def connecting_rod():
    """X = 0 is the nominal horn-end hole and X = ROD_LEN the single wing-end hole (bracket).
    The horn end also has the ROD_ADJ spare holes: a hole at offset d there makes the rod ROD_LEN + d long."""
    xs = [-d for d in (0.0,) + tuple(ROD_ADJ)]
    outline = hull(circle(min(xs), 0, ROD_END_R, 48) + circle(ROD_LEN, 0, ROD_END_R, 48))
    holes = [circle(ROD_LEN, 0, HOLE / 2, 32)] + [circle(x, 0, HOLE / 2, 32) for x in xs]
    return extrude(outline, holes, 0, ROD_T, XY)

def servo_mount():
    """Holds the MG996R on its side; the servo tabs bolt to the front face of the wall (Y = WALL_T).
    X = 0 is the body centre; the shaft is at X = +SHAFT_TO_BODY_CENTER (toward the wing), Z = SHAFT_H."""
    zb = SHAFT_H - SERVO_W / 2                     # bottom of the body opening
    zt = TABLE_UNDERSIDE - 1.5                     # top of the wall posts, 1.5 mm below the table
    hw = 34.0
    # U-shaped wall: open at the top so nothing sits between the servo and the table
    wall = [(-hw, FLANGE_T), (hw, FLANGE_T), (hw, zt), (SERVO_L / 2, zt), (SERVO_L / 2, zb),
            (-SERVO_L / 2, zb), (-SERVO_L / 2, zt), (-hw, zt)]
    zc = SHAFT_H
    holes = [circle(sx * TAB_HOLE_DX / 2, zc + sy * TAB_HOLE_DY / 2, HOLE / 2, 24) for sx in (-1, 1) for sy in (-1, 1)]
    tris = extrude(wall, holes, -WALL_T, 0, XZ)
    # flange on the base plate
    flange = [(-42, -28), (42, -28), (42, 14), (-42, 14)]
    fh = [circle(x, y, 1.8, 24) for x in (-38, 38) for y in (-22, 8)]
    tris += extrude(flange, fh, 0, FLANGE_T, XY)
    # two gussets behind the wall (the servo body passes through to this side)
    g = [(0, FLANGE_T), (-20, FLANGE_T), (0, 30)]
    for x0 in (-hw, hw - 4):
        tris += extrude(g, [], x0, x0 + 4, YZ)
    return tris


def check(name, tris):
    edges = {}
    for t in tris:
        for i in range(3):
            a = tuple(round(x, 6) for x in t[i]); b = tuple(round(x, 6) for x in t[(i + 1) % 3])
            edges[(a, b)] = edges.get((a, b), 0) + 1
    open_e = sum(1 for (a, b), n in edges.items() if edges.get((b, a), 0) != n)
    vol = sum((a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6 for a, b, c in tris)
    xs = [p[i] for t in tris for p in t for i in (0,)]; ys = [p[1] for t in tris for p in t]; zs = [p[2] for t in tris for p in t]
    print("%-18s %5d triangles  volume %7.0f mm3  size %.1f x %.1f x %.1f  unmatched edges %d" % (
        name, len(tris), vol, max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs), open_e))


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    parts = {
        'wing_bracket': wing_bracket(),
        'counter_plate': counter_plate(),
        'horn_extension': horn_extension(),
        'connecting_rod': connecting_rod(),
        'servo_mount': servo_mount(),
    }
    for name, tris in parts.items():
        check(name, tris)
        write_stl(os.path.join(here, name + '.stl'), tris)
