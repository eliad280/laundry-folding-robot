# Laundry Folding Robot

A robotics course project: a robot that folds a shirt using four folding wings (right, left, bottom, top). Each wing is moved by a servo through a crank and connecting-rod linkage and a curved arm. An **Arduino Uno** runs the sequence as a finite state machine (FSM), and an ultrasonic sensor detects when a shirt has been placed.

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

Each servo is mounted flat on the base plate. The servo horn acts as a crank, and a connecting rod links it to a curved arm. The arm is glued to the wing and pivots on a hinge bracket at the table edge, so the wing swings down over the edge to fold the shirt.

```
servo horn (crank) --- connecting rod --- curved arm (glued to wing) --- hinge bracket (table edge)
```

- The servo angle is not the wing angle. It depends on the crank length and on which horn hole the rod is attached to.
- A hole closer to the servo axis gives more force and less travel. A hole farther out gives more travel and less force.
- The servo's real angular range may be less than 180° (an MG996R often gives about 120°). Check it on the actual servo before choosing `FOLD_ANGLE`.
- Avoid positions where the crank and the rod line up in a straight line (dead center), where the linkage can jam.

## Materials

- **Work surface and wings:** foam board (kapa).
- **Curved arms:** 3D printed (PETG recommended over PLA), glued to the wings. Give each arm a wide, flat gluing flange so the load is spread over a large area, and reinforce the wing locally where the arm is glued.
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
| `STEP_DELAY_MS` | Wing speed. Smaller = faster |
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
visualization/
  robot3d.html    Interactive 3D model of the robot (open in a browser): wings, linkage and servo torque
README.md
CLAUDE.md         Project rules
```
