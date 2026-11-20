# Laundry Folding Robot

A robotics course project: a robot that folds a shirt using three wings (right, left, bottom), each driven directly by a servo. An **Arduino Uno** runs the sequence as a finite state machine (FSM), and an ultrasonic sensor detects when a shirt has been placed.

> Status: the code and wiring were written for simulation in Wokwi. Calibration on real hardware has not been done yet, and the simulation has not been verified end to end.

## Components

| Component | Qty | Purpose |
|---|---|---|
| Arduino Uno | 1 | Controller |
| DS3218 Pro servo (180° version) | 3 | Right, left and bottom wings |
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
- **FOLD_RIGHT / FOLD_LEFT / FOLD_BOTTOM** – each wing moves in smooth steps to `FOLD_ANGLE` and back.
- **RESET** – returns all wings to rest and waits for the shirt to be removed before going back to IDLE.

## Wiring (simulation)

| Component | Arduino pin |
|---|---|
| Right servo | 9 |
| Left servo | 10 |
| Bottom servo | 11 |
| HC-SR04 TRIG | 7 |
| HC-SR04 ECHO | 6 |
| Button (to GND, `INPUT_PULLUP`) | 2 |

On real hardware the servos connect to PCA9685 channels 0, 1 and 2.

## Running in Wokwi

1. Create a new Arduino Uno project at [wokwi.com](https://wokwi.com).
2. Paste the contents of the files in `wokwi/` into the tabs with the same names: `sketch.ino`, `diagram.json`, `libraries.txt`.
3. Click Start Simulation.
4. To start the sequence, set the HC-SR04 `distance` below 15 cm (or press the button).
5. Follow the states in the Serial Monitor.

## Moving to real hardware

In `wokwi/sketch.ino`:

```cpp
#define USE_PCA9685 1
```

and add the **Adafruit PWM Servo Driver Library**.

### Calibration

The values at the top of the sketch are only a starting point:

| Constant | Meaning |
|---|---|
| `FOLD_ANGLE` | Fold angle (170 rather than 180, since a "180°" servo often does not reach the end) |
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
  diagram.json    Wokwi wiring diagram
  libraries.txt   Libraries for the simulation
README.md
CLAUDE.md         Project rules
```
