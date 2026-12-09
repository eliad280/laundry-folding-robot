# Printed linkage parts

Print 4 of each part (one set per wing). `python make_parts.py` regenerates the STL files; all dimensions are parameters at the top of the script.

| Part | Print orientation | Purpose |
|---|---|---|
| `wing_bracket.stl` | plate on the bed | Glued and bolted under the wing; the rod pivots in the tab hole |
| `counter_plate.stl` | flat | On top of the wing over the bracket, so the bolts do not pull through the foam |
| `horn_extension.stl` | pocket on the bed | Screws onto the stock round disc horn; nominal rod hole 33.5 mm from the shaft, plus spare holes at 28.5 and 23.5 mm (shorter crank = less stroke, more torque margin) and 38.5 mm (longer crank; the horn then nearly hits the table at full fold, so limit the servo angle) |
| `connecting_rod.stl` | flat | Nominal 26.9 mm hole to hole, single hole at the wing end; the servo-horn end has the nominal hole plus spares at 21.9, 31.9 and 36.9 mm |
| `servo_mount.stl` | flange on the bed | Holds the MG996R on its side, shaft parallel to the hinge, 26.6 mm above the base plate |

Open `visualization/assembly.html` in a browser to see every part in place, step by step, with an exploded view and the linkage moving (`python build_assembly.py` rebuilds it after a parameter change).

Material: PETG (or PLA), 4 walls, at least 40% infill. All holes are 3.3 mm for M3 bolts with nylon lock nuts; do not tighten the pivots fully.

## Geometry (side view, measured from the hinge line, table top 48 mm above the base plate)

- Rod hole on the bracket: 26.7 mm into the wing, 7 mm below the wing underside.
- Servo shaft: 6 mm toward the wing from the hinge line, 21.4 mm below the table top. The shaft end of the servo body points toward the wing.
- Horn at servo angle 0 (wing flat): pointing toward the wing and 36 deg downward.

## Assembly notes

- Measure the stock disc horn diameter and set `DISC_D` (+0.4 mm) before printing the horn extension, and check that the outermost holes of the disc are 7 mm from its centre (`DISC_HOLE_R`). Put the disc in the pocket and lock the extension to it with two M2 x 6 self-tapping screws through the 2.4 mm holes; without them the pocket only centres the disc and no torque is transmitted. The stock centre screw then goes through the 7 mm hole.
- At full fold (servo 107 deg, wing 120 deg) the horn extension clears the table edge by only about 1 mm, so do not command more than 107 deg.
- Along the hinge direction the order is: servo, horn extension, rod, bracket tab. Bolt the servo, horn and rod first, then glue the bracket so its tab sits flat next to the rod end.
- The bracket plate sits on the side of the tab away from the rod.
