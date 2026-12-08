"""Build visualization/assembly.html: a self-contained WebGL viewer of the printed parts in the
assembled linkage. The five STL meshes are embedded, so the page opens from disk with no network.

Run:  python build_assembly.py
"""
import base64, json, math, os, struct
import make_parts as mp

HERE = os.path.dirname(os.path.abspath(__file__))

S = (6.0, -21.4)          # servo shaft, side view, hinge at the origin
P0 = (26.7, -15.0)        # rod pivot on the wing bracket
BASE_Y = -48.0            # top of the base plate

def solve_th0():
    f = lambda t: math.hypot(P0[0] - (S[0] + mp.HORN_LEN * math.cos(t)), P0[1] - (S[1] + mp.HORN_LEN * math.sin(t))) - mp.ROD_LEN
    lo, hi = math.radians(-60), 0.0
    for _ in range(80):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0: hi = m
        else: lo = m
    return math.degrees(lo)

def mesh_b64(tris):
    flat = [c for t in tris for p in t for c in p]
    return base64.b64encode(struct.pack('<%df' % len(flat), *flat)).decode()

parts = {
    'servo_mount': mp.servo_mount(),
    'horn_extension': mp.horn_extension(),
    'connecting_rod': mp.connecting_rod(),
    'wing_bracket': mp.wing_bracket(),
    'counter_plate': mp.counter_plate(),
}
params = {
    'S': S, 'P0': P0, 'CR': mp.HORN_LEN, 'ROD': mp.ROD_LEN, 'TH0': solve_th0(),
    'MOUNT_X0': S[0] - mp.SHAFT_TO_BODY_CENTER, 'BASE_Y': BASE_Y, 'SHAFT_H': mp.SHAFT_H,
    'DISC_HOLE_R': mp.DISC_HOLE_R,
}
tpl = open(os.path.join(HERE, 'assembly_template.html'), encoding='utf-8').read()
html = tpl.replace('/*MESH_JSON*/{}', json.dumps({k: mesh_b64(v) for k, v in parts.items()})) \
          .replace('/*PARAMS_JSON*/{}', json.dumps(params))
out = os.path.join(HERE, '..', 'visualization', 'assembly.html')
open(out, 'w', encoding='utf-8').write(html)
print('wrote', os.path.normpath(out), '%.0f KB' % (len(html) / 1024), 'TH0 %.2f deg' % params['TH0'])
