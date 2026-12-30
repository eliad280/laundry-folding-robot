# Laundry Folding Robot

A robotics course project: a robot that folds a shirt using four folding wings (right, left, bottom, top). Each wing is moved by a servo through a crank and connecting-rod linkage and a small bracket under the wing. An **Arduino Uno** runs the sequence as a finite state machine (FSM), and an ultrasonic sensor detects when a shirt has been placed.

> Status: work in progress. The code is written, but the robot has not been built or calibrated yet.

## Components

| Component | Qty | Purpose |
|---|---|---|
| Arduino Uno | 1 | Controller |
| MG996R servo (180° positional version, not the 360° continuous-rotation one) | 4 | Crank drive for the right, left, bottom and top wings |
| PCA9685 (I2C servo driver) | 1 | Drives the servos on real hardware |
| HC-SR04 | 1 | Shirt detection |
| Push button | 1 | Manual start |
| 6V power supply, 5A or more | 1 | Servo power (separate from the Arduino) |
| USB A-B cable | 1 | Programs the Arduino and powers it (5V from a computer or USB charger) |
| Dupont jumper wires (male-male, male-female, female-female) | ~10+ | Signal wiring: button, HC-SR04 and PCA9685 I2C |
| Breadboard (small) | 1 | Button and shared connections |
| Thick wire, 18-20 AWG | a few meters | Servo power (PCA9685 V+ and GND) |
| Electrolytic capacitor, 1000µF 25V (observe polarity) | 1-2 | Smooths the servo power rail, across V+ and GND at the PCA9685 |

> The grounds of the 6V supply, the PCA9685 and the Arduino must be connected together (common GND).

## State machine

```
IDLE → DETECTED → FOLD_RIGHT → FOLD_LEFT → FOLD_BOTTOM → FOLD_TOP → RESET → IDLE
```

- **IDLE** – waits for a shirt: distance below `DETECT_CM` for `DETECT_HOLD_MS`, or a button press.
- **DETECTED** – a `COUNTDOWN_MS` countdown so the user can move their hands away.
- **FOLD_RIGHT / FOLD_LEFT / FOLD_BOTTOM / FOLD_TOP** – each servo moves in smooth steps to `FOLD_ANGLE` and back, swinging its wing over the table edge.
- **RESET** – returns all wings to rest and waits for the shirt to be removed before going back to IDLE.

## Mechanism

Each servo lies on its side in a printed mount on the base plate, with its shaft parallel to the wing hinge. A printed horn extension acts as a crank, and a connecting rod links it to a small bracket glued and bolted under the wing, so the wing swings about its hinge at the table edge to fold the shirt. The table top sits 48 mm above the base plate; the exact geometry is in `cad/README.md`.

```
servo horn extension (crank) --- connecting rod --- wing bracket (under the wing) --- wing hinge (table edge)
```

- The servo angle is not the wing angle. It depends on the crank length and on which horn hole the rod is attached to.
- A hole closer to the servo axis gives more force and less travel. A hole farther out gives more travel and less force.
- The servo's real angular range may be less than 180° (an MG996R often gives about 120°). Check it on the actual servo before choosing `FOLD_ANGLE`.
- Avoid positions where the crank and the rod line up in a straight line (dead center), where the linkage can jam.

## Materials

- **Work surface and wings:** foam board (kapa).
- **Linkage parts:** 3D printed (PETG recommended over PLA): wing brackets with counter plates, horn extensions, connecting rods and servo mounts. STL files and print settings are in `cad/`. The bracket is bolted through the wing to a counter plate so the load is spread over the foam.
- **Frame, base and hinge brackets:** rigid material (wood, plastic or metal), so screws are never driven directly into foam board.

## Wiring

| Component | Arduino pin |
|---|---|
| Right servo | 9 |
| Left servo | 10 |
| Bottom servo | 11 |
| Top servo | 12 |
| HC-SR04 TRIG | 7 |
| HC-SR04 ECHO | 6 |
| Button (to GND, `INPUT_PULLUP`) | 2 |

This is the direct-pin mode (`USE_PCA9685 0`), where the servos connect straight to the Arduino pins. In PCA9685 mode (`USE_PCA9685 1`) the servos connect to PCA9685 channels 0, 1, 2 and 3 instead.

## Using the PCA9685 driver

In the sketch (`wokwi/sketch.ino`):

```cpp
#define USE_PCA9685 1
```

and add the **Adafruit PWM Servo Driver Library**.

### Calibration

The values at the top of the sketch are only a starting point:

| Constant | Meaning |
|---|---|
| `FOLD_ANGLE` | Servo angle at full fold. This is the servo angle, not the wing angle. With the linkage it is likely well below 170°, so find it by trial |
| `FOLD_STEP_DELAY_MS` | Wing speed going up, in ms per degree. Smaller = faster |
| `RETURN_STEP_DELAY_MS` | Wing speed going down. Kept slow so the wing does not slam |
| `FOLD_HOLD_MS` | Pause at the top before the wing returns |
| `DETECT_CM` | Shirt detection distance |
| `SERVO_MIN` / `SERVO_MAX` | PCA9685 pulse range, roughly 500–2500µs |

### Safety notes

- Motion is blocking: the button does not stop a wing that is already moving. A physical power cutoff for the servo supply is recommended.
- The servos draw high current, so power them from a separate supply and join the grounds.

## Repository layout

```
wokwi/
  sketch.ino      Arduino code (FSM)
  diagram.json    Wiring diagram
  libraries.txt   Libraries
cad/
  make_parts.py   Generates the STL files for the printed linkage parts
  build_assembly.py, assembly_template.html   Build visualization/assembly.html
  *.stl           Printed parts (4 of each)
  README.md       Print settings, geometry and assembly notes
visualization/
  robot3d.html    Interactive 3D model of the robot (open in a browser): wings, linkage and servo torque
  assembly.html   Step-by-step assembly of the printed parts, with exploded view (open in a browser; generated by cad/build_assembly.py)
README.md
CLAUDE.md         Project rules
```
