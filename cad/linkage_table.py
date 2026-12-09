"""Print a calibration table for every horn-hole / rod-hole combination of the printed linkage.

Side-view model (same numbers as build_assembly.py): hinge at the origin, servo shaft S, rod pivot
on the wing bracket P0. For each combination it reports
  HOME  servo angle that puts the wing flat, when the disc horn is mounted like the nominal build
        (nominal horn angle -36 deg at servo 0). Negative = remount the disc rotated one or more splines.
  FOLD  servo angle that gives a 120 deg wing (None = never reaches it)
  MAX   wing angle at servo HOME + 107 (the limit that keeps the nominal horn clear of the table)

Run:  python linkage_table.py
"""
import math
import make_parts as mp

S = (6.0, -21.4)
P0 = (26.7, -15.0)
NOMINAL_TH0 = -36.1          # horn angle (deg from +X) at wing flat, nominal build
R = math.hypot(*P0)
A0 = math.atan2(P0[1], P0[0])


def flat_angle(crank, rod):
    """Horn angle (deg) at which the wing is flat, or None if the rod cannot reach."""
    f = lambda t: math.hypot(P0[0] - (S[0] + crank * math.cos(t)), P0[1] - (S[1] + crank * math.sin(t))) - rod
    lo, hi = math.radians(-60), 0.0
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(80):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0: hi = m
        else: lo = m
    return math.degrees(lo)


def wing_curve(crank, rod, th0):
    """Wing angle for each servo step (deg from the flat position), following the same branch."""
    out, ph = {}, 0.0
    for th in range(0, 141):
        a = math.radians(th0 + th)
        c = (S[0] + crank * math.cos(a), S[1] + crank * math.sin(a))
        g = lambda f: math.hypot(R * math.cos(A0 + math.radians(f)) - c[0], R * math.sin(A0 + math.radians(f)) - c[1]) - rod
        lo, hi = ph - 1, ph + 6
        if g(lo) * g(hi) > 0:
            break
        for _ in range(50):
            m = (lo + hi) / 2
            if g(lo) * g(m) <= 0: hi = m
            else: lo = m
        ph = lo
        out[th] = ph
    return out


def main():
    cranks = sorted(mp.HORN_LEN + d for d in (0.0,) + tuple(mp.HORN_EXTRA))
    rods = sorted(mp.ROD_LEN + d for d in (0.0,) + tuple(mp.ROD_ADJ))
    print("| Horn hole (mm) | Rod hole (mm) | HOME (flat) | FOLD (120 deg wing) | Wing at HOME+107 |")
    print("|---|---|---|---|---|")
    for c in cranks:
        for r in rods:
            th0 = flat_angle(c, r)
            if th0 is None:
                print("| %.1f | %.1f | impossible | - | - |" % (c, r))
                continue
            home = th0 - NOMINAL_TH0
            curve = wing_curve(c, r, th0)
            fold = next((t for t, p in curve.items() if p >= 120), None)
            mx = curve.get(107)
            print("| %.1f | %.1f | %+.0f | %s | %s |" % (
                c, r, home,
                "%+.0f" % (home + fold) if fold is not None else "not reached",
                "%.0f deg" % mx if mx is not None else "-"))


if __name__ == '__main__':
    main()
