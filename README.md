# Laundry Folding Robot

A robotics course project: a robot that folds a shirt using three folding fingers (right, left, bottom). Each finger is moved by a servo through a crank and connecting-rod linkage. An **Arduino Uno** runs the sequence as a finite state machine (FSM), and an ultrasonic sensor detects when a shirt has been placed.

> Status: work in progress. The code is written, but the robot has not been built or calibrated yet.

## Components

| Component | Qty | Purpose |
|---|---|---|
| Arduino Uno | 1 | Controller |
| DS3218 Pro servo (180° version) | 3 | Crank drive for the right, left and bottom fingers |
| PCA9685 (I2C servo driver) | 1 | Drives the servos on real hardware |
| HC-SR04 | 1 | Shirt detection |
| Push button | 1 | Manual start |
| 6V power supply, 5A or more | 1 | Servo power (separate from the Arduino) |

## State machine

```
IDLE → DETECTED → FOLD_RIGHT → FOLD_LEFT → FOLD_BOTTOM → RESET → IDLE
```

- **IDLE** – waits for a shirt: distance below `DETECT_CM` for `DETECT_HOLD_MS`, or a button press.
- **DETECTED** – a `COUNTDOWN_MS` countdown so the user can move their hands away.
- **FOLD_RIGHT / FOLD_LEFT / FOLD_BOTTOM** – each servo moves in smooth steps to `FOLD_ANGLE` and back, swinging its finger over the table edge.
- **RESET** – returns all fingers to rest and waits for the shirt to be removed before going back to IDLE.

## Mechanism

Each servo is mounted flat on the base plate. The servo horn acts as a crank, and a connecting rod links it to a curved finger. The finger pivots on a hinge bracket at the table edge and swings down over the edge to fold the shirt.

```
servo horn (crank) --- connecting rod --- curved finger --- hinge bracket (table edge)
```

- The servo angle is not the finger angle. It depends on the crank length and on which horn hole the rod is attached to.
- A hole closer to the servo axis gives more force and less travel. A hole farther out gives more travel and less force.
- Avoid positions where the crank and the rod line up in a straight line (dead center), where the linkage can jam.

## Wiring

| Component | Arduino pin |
|---|---|
| Right servo | 9 |
| Left servo | 10 |
| Bottom servo | 11 |
| HC-SR04 TRIG | 7 |
| HC-SR04 ECHO | 6 |
| Button (to GND, `INPUT_PULLUP`) | 2 |

This is the direct-pin mode (`USE_PCA9685 0`), where the servos connect straight to the Arduino pins. In PCA9685 mode (`USE_PCA9685 1`) the servos connect to PCA9685 channels 0, 1 and 2 instead.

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
| `FOLD_ANGLE` | Servo angle at full fold. This is the servo angle, not the finger angle. With the linkage it is likely well below 170°, so find it by trial |
| `STEP_DELAY_MS` | Finger speed. Smaller = faster |
| `DETECT_CM` | Shirt detection distance |
| `SERVO_MIN` / `SERVO_MAX` | PCA9685 pulse range, roughly 500–2500µs |

### Safety notes

- Motion is blocking: the button does not stop a finger that is already moving. A physical power cutoff for the servo supply is recommended.
- The servos draw high current, so power them from a separate supply and join the grounds.

## Repository layout

```
wokwi/
  sketch.ino      Arduino code (FSM)
  diagram.json    Wiring diagram
  libraries.txt   Libraries
README.md
CLAUDE.md         Project rules
```
