"""Combine the printed linkage parts into ready-to-print plates (binary STL).

plate_1_single_set.stl   one set of 5 parts (test print)
plate_2_three_sets.stl   three more sets (15 parts)
plate_3_no_mount.stl    four sets of every part except the servo mount (16 parts)
plate_4_no_mount_single_set.stl   one set of every part except the servo mount (4 parts)
plate_5_horn_and_rod.stl   one horn extension and one connecting rod (2 parts)
plate_6_three_mounts.stl   three servo mounts in two columns, 2 + 1 (32 mm apart)

Parts keep the print orientation they have in their own STL files; they are only
translated so that each sits on the bed (z = 0) in its own slot, GAP mm apart
(BRIM_GAP on the plates meant for a brim). The slots
are chosen so the whole plate is as close to a square as possible.
Usage: python make_plates.py [--horn-up]
"""
import itertools
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["servo_mount", "horn_extension", "connecting_rod", "wing_bracket", "counter_plate"]
FLIPPED = {"horn_extension"} if "--horn-up" in sys.argv else set()   # --horn-up: pocket facing up, no support needed
SUFFIX = "_horn_up" if FLIPPED else ""
GAP = 8.0          # mm between parts (default)
BRIM_GAP = 24.0    # mm between parts on plates meant to be printed with a brim
MOUNT_GAP = 32.0   # mm between the servo mounts on plate_6 (brim)
BED_W = 280.0      # usable width (the CR-10 Smart bed is 300 mm)


def read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    tris = []
    for i in range(n):
        v = struct.unpack("<12f", data[84 + 50 * i:84 + 50 * i + 48])
        tris.append((v[0:3], [v[3:6], v[6:9], v[9:12]]))
    return tris


def bbox(tris):
    pts = [p for _, t in tris for p in t]
    return [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]


def write_stl(path, tris, name):
    out = bytearray(name.encode()[:79].ljust(80, b"\0"))
    out += struct.pack("<I", len(tris))
    for nrm, t in tris:
        out += struct.pack("<12fH", *nrm, *t[0], *t[1], *t[2], 0)
    open(path, "wb").write(out)


def shelf(order, sizes, width, gap):
    """Row-by-row packing of (part) names into a strip of the given width."""
    x = y = row_h = max_x = 0.0
    out = []
    for p in order:
        w, d = sizes[p]
        if x + w > width:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        out.append((p, x, y))
        max_x = max(max_x, x + w)
        x += w + gap
        row_h = max(row_h, d)
    return out, max_x, y + row_h


def pack_square(items, sizes, gap=GAP):
    """Arrange the parts so the plate footprint is as close to a square as possible
    (smallest longer side, then smallest area). Parts are only moved, never rotated."""
    if len(items) <= 6:
        orders = sorted(set(itertools.permutations(items)))      # small plates: try every order (sorted: reproducible)
    else:
        orders = [sorted(items, key=lambda p: -sizes[p][1]),
                  sorted(items, key=lambda p: -sizes[p][0]),
                  sorted(items, key=lambda p: -sizes[p][0] * sizes[p][1])]
    best = None
    for order in orders:
        for width in range(int(max(sizes[p][0] for p in items)), int(BED_W) + 1):
            layout, w, d = shelf(order, sizes, width, gap)
            if max(w, d) > BED_W:
                continue
            score = (max(w, d), w * d)
            if best is None or score < best[0]:
                best = (score, layout, w, d)
    if best is None:
        raise SystemExit("parts do not fit on the bed")
    return best[1], best[2], best[3]


def build(sets, filename, names=PARTS, gap=GAP, columns=None):
    parts = {}
    for p in names:
        tris = read_stl(os.path.join(HERE, p + ".stl"))
        if p in FLIPPED:
            tris = [((n[0], -n[1], -n[2]), [(a, -b, -c) for a, b, c in t]) for n, t in tris]   # 180 deg about X
        lo, hi = bbox(tris)
        parts[p] = (tris, lo, hi)
    items = []                      # one entry per printed part
    for _ in range(sets):
        for p in names:
            items.append(p)
    sizes = {p: (parts[p][2][0] - parts[p][1][0], parts[p][2][1] - parts[p][1][1]) for p in names}
    if columns:                     # fixed number of columns instead of the squarest layout
        width = columns * max(w for w, _ in sizes.values()) + (columns - 1) * gap
        layout, total_x, total_y = shelf(items, sizes, width, gap)
    else:
        layout, total_x, total_y = pack_square(items, sizes, gap)
    placed = []
    for p, x, y in layout:
        tris, lo, hi = parts[p]
        w, d = sizes[p]
        dx, dy, dz = x - lo[0], y - lo[1], -lo[2]
        placed.append((p, x, y, w, d))
        out_t = [(n, [(a + dx, b + dy, c + dz) for a, b, c in t]) for n, t in tris]
        yield_tris.extend(out_t)
    filename = filename.replace(".stl", SUFFIX + ".stl")
    write_stl(os.path.join(HERE, filename), yield_tris, filename)
    print("%s: %d parts, footprint %.0f x %.0f mm" % (filename, len(items), total_x, total_y))
    # overlap check
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            a, b = placed[i], placed[j]
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                raise SystemExit("overlap: %s / %s" % (a[0], b[0]))


NO_MOUNT = [p for p in PARTS if p != "servo_mount"]
for sets, fn, names in ((1, "plate_1_single_set.stl", PARTS), (3, "plate_2_three_sets.stl", PARTS),
                        (4, "plate_3_no_mount.stl", NO_MOUNT),
                        (1, "plate_4_no_mount_single_set.stl", NO_MOUNT),
                        (1, "plate_5_horn_and_rod.stl", ["horn_extension", "connecting_rod"]),
                        (3, "plate_6_three_mounts.stl", ["servo_mount"])):
    if FLIPPED and not FLIPPED & set(names):
        continue          # nothing to flip: the normal plate is the only variant
    yield_tris = []
    if fn.startswith("plate_6"):
        build(sets, fn, names, MOUNT_GAP, columns=2)
        continue
    build(sets, fn, names, BRIM_GAP if fn.startswith(("plate_4", "plate_5")) else GAP)
