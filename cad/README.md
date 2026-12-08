# Printed linkage parts

Print 4 of each part (one set per wing). `python make_parts.py` regenerates the STL files; all dimensions are parameters at the top of the script.

| Part | Print orientation | Purpose |
|---|---|---|
| `wing_bracket.stl` | plate on the bed | Glued and bolted under the wing; the rod pivots in the tab hole |
| `counter_plate.stl` | flat | On top of the wing over the bracket, so the bolts do not pull through the foam |
| `horn_extension.stl` | pocket on the bed | Screws onto the stock round disc horn; rod hole 33.5 mm from the shaft |
| `connecting_rod.stl` | flat | 26.9 mm hole to hole |
| `servo_mount.stl` | flange on the bed | Holds the MG996R on its side, shaft parallel to the hinge, 26.6 mm above the base plate |

Material: PETG (or PLA), 4 walls, at least 40% infill. All holes are 3.3 mm for M3 bolts with nylon lock nuts; do not tighten the pivots fully.

## Geometry (side view, measured from the hinge line, table top 48 mm above the base plate)

- Rod hole on the bracket: 26.7 mm into the wing, 7 mm below the wing underside.
- Servo shaft: 6 mm toward the wing from the hinge line, 21.4 mm below the table top. The shaft end of the servo body points toward the wing.
- Horn at servo angle 0 (wing flat): pointing toward the wing and 36 deg downward.

## Assembly notes

- Measure the stock disc horn diameter and set `DISC_D` (+0.4 mm) before printing the horn extension. Put the disc in the pocket, drill through two of the disc holes into the extension, and fix it with small self-tapping screws.
- Along the hinge direction the order is: servo, horn extension, rod, bracket tab. Bolt the servo, horn and rod first, then glue the bracket so its tab sits flat next to the rod end.
- The bracket plate sits on the side of the tab away from the rod.
