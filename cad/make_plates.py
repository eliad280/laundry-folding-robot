"""Combine the printed linkage parts into ready-to-print plates (binary STL).

plate_1_single_set.stl   one set of 5 parts (test print)
plate_2_three_sets.stl   three more sets (15 parts)

Parts keep the print orientation they have in their own STL files; they are only
translated so that each sits on the bed (z = 0) in its own slot, GAP mm apart.
Usage: python make_plates.py [--horn-up]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["servo_mount", "horn_extension", "connecting_rod", "wing_bracket", "counter_plate"]
FLIPPED = {"horn_extension"} if "--horn-up" in sys.argv else set()   # --horn-up: pocket facing up, no support needed
SUFFIX = "_horn_up" if FLIPPED else ""
GAP = 8.0          # mm between parts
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


def build(sets, filename):
    parts = {}
    for p in PARTS:
        tris = read_stl(os.path.join(HERE, p + ".stl"))
        if p in FLIPPED:
            tris = [((n[0], -n[1], -n[2]), [(a, -b, -c) for a, b, c in t]) for n, t in tris]   # 180 deg about X
        lo, hi = bbox(tris)
        parts[p] = (tris, lo, hi)
    items = []                      # one entry per printed part
    for _ in range(sets):
        for p in PARTS:
            items.append(p)
    # shelf packing, tallest footprint first
    items.sort(key=lambda p: -(parts[p][2][1] - parts[p][1][1]))
    x = y = row_h = 0.0
    placed = []
    for p in items:
        tris, lo, hi = parts[p]
        w, d = hi[0] - lo[0], hi[1] - lo[1]
        if x + w > BED_W:
            x, y, row_h = 0.0, y + row_h + GAP, 0.0
        dx, dy, dz = x - lo[0], y - lo[1], -lo[2]
        placed.append((p, x, y, w, d))
        out_t = [(n, [(a + dx, b + dy, c + dz) for a, b, c in t]) for n, t in tris]
        yield_tris.extend(out_t)
        x += w + GAP
        row_h = max(row_h, d)
    total_y = y + row_h
    filename = filename.replace(".stl", SUFFIX + ".stl")
    write_stl(os.path.join(HERE, filename), yield_tris, filename)
    print("%s: %d parts, footprint %.0f x %.0f mm" % (filename, len(items), BED_W if y else x - GAP, total_y))
    # overlap check
    for i in range(len(placed)):
        for j in range(i + 1, len(placed)):
            a, b = placed[i], placed[j]
            if a[1] < b[1] + b[3] and b[1] < a[1] + a[3] and a[2] < b[2] + b[4] and b[2] < a[2] + a[4]:
                raise SystemExit("overlap: %s / %s" % (a[0], b[0]))


for sets, fn in ((1, "plate_1_single_set.stl"), (3, "plate_2_three_sets.stl")):
    yield_tris = []
    build(sets, fn)
