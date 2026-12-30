// Laundry folding robot - Finite State Machine
// USE_PCA9685 = 0 -> Wokwi simulation (servos directly on pins 9/10/11/12)
// USE_PCA9685 = 1 -> real hardware (PCA9685 on I2C, servos on channels 0/1/2/3)
#define USE_PCA9685 0

#include <Servo.h>
#if USE_PCA9685
  #include <Wire.h>
  #include <Adafruit_PWMServoDriver.h>
  Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);
  const int SERVO_MIN = 102;   // ~500us  at 50Hz (4096 ticks / 20ms)
  const int SERVO_MAX = 512;   // ~2500us
#else
  Servo servoRight, servoLeft, servoBottom, servoTop;
#endif

// ---------- Pins ----------
const int PIN_SERVO_R = 9;
const int PIN_SERVO_L = 10;
const int PIN_SERVO_B = 11;
const int PIN_SERVO_T = 12;
const int PIN_TRIG    = 7;
const int PIN_ECHO    = 6;
const int PIN_BUTTON  = 2;     // manual start (to GND, INPUT_PULLUP)

// ---------- Tuning (calibrate on the real robot) ----------
const int  HOME_ANGLE        = 0;     // wing flat
const int  FOLD_ANGLE        = 107;   // servo angle at full fold (calibrate on the robot)
const unsigned long FOLD_MS   = 350;    // time for the fast way up
const unsigned long RETURN_MS = 1800;   // time for the gentle way down
const unsigned long FOLD_HOLD_MS = 200; // lets the wing reach the top before returning
const int  DETECT_CM         = 15;    // shirt present if distance < this
const unsigned long DETECT_HOLD_MS = 1000;   // must be detected this long
const unsigned long COUNTDOWN_MS   = 3000;   // safety delay before moving
const unsigned long PAUSE_MS       = 500;    // pause between steps

enum State { IDLE, DETECTED, FOLD_RIGHT, FOLD_LEFT, FOLD_BOTTOM, FOLD_TOP, RESET };
State state = IDLE;
unsigned long stateStart = 0;
unsigned long detectStart = 0;
const int NUM_WINGS = 4;
float curAngle[NUM_WINGS] = {HOME_ANGLE, HOME_ANGLE, HOME_ANGLE, HOME_ANGLE};   // 0=R 1=L 2=B 3=T

// Servo direction per channel (0=R 1=L 2=B 3=T). true = the servo turns the other way.
const bool SERVO_REVERSED[NUM_WINGS] = {true, true, true, true};
const int  REVERSED_HOME = 170;   // servo position of a flat wing when reversed (kept off the end stop)

// ---------- Low level ----------
void writeAngle(int ch, float angle) {
  float out = SERVO_REVERSED[ch] ? REVERSED_HOME - angle : angle;
#if USE_PCA9685
  pwm.setPWM(ch, 0, (int)(SERVO_MIN + out * (SERVO_MAX - SERVO_MIN) / 180.0 + 0.5));
#else
  if (ch == 0) servoRight.write((int)(out + 0.5));
  else if (ch == 1) servoLeft.write((int)(out + 0.5));
  else if (ch == 2) servoBottom.write((int)(out + 0.5));
  else servoTop.write((int)(out + 0.5));
#endif
  curAngle[ch] = angle;
}

// Smooth move: a new position every 20 ms (one servo pulse), easing in and out
void moveWing(int ch, int target, unsigned long durationMs) {
  float start = curAngle[ch];
  unsigned long t0 = millis();
  float p = 0;
  while (p < 1) {
    p = (millis() - t0) / (float)durationMs;
    if (p > 1) p = 1;
    writeAngle(ch, start + (target - start) * p * p * (3 - 2 * p));
    delay(20);
  }
}

long readDistanceCm() {
  digitalWrite(PIN_TRIG, LOW);  delayMicroseconds(2);
  digitalWrite(PIN_TRIG, HIGH); delayMicroseconds(10);
  digitalWrite(PIN_TRIG, LOW);
  long us = pulseIn(PIN_ECHO, HIGH, 30000UL);
  if (us == 0) return 999;      // no echo
  return us / 58;
}

void setState(State s) {
  state = s;
  stateStart = millis();
  const char* names[] = {"IDLE","DETECTED","FOLD_RIGHT","FOLD_LEFT","FOLD_BOTTOM","FOLD_TOP","RESET"};
  Serial.print("State -> "); Serial.println(names[s]);
}

// ---------- Arduino ----------
void setup() {
  Serial.begin(9600);
  Serial.println("Sketch version 3: reversed servos, smooth motion");
  pinMode(PIN_TRIG, OUTPUT);
  pinMode(PIN_ECHO, INPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
#if USE_PCA9685
  pwm.begin();
  pwm.setPWMFreq(50);
#else
  servoRight.attach(PIN_SERVO_R);
  servoLeft.attach(PIN_SERVO_L);
  servoBottom.attach(PIN_SERVO_B);
  servoTop.attach(PIN_SERVO_T);
#endif
  for (int i = 0; i < NUM_WINGS; i++) writeAngle(i, HOME_ANGLE);
  delay(500);
  setState(IDLE);
}

void loop() {
  switch (state) {

    case IDLE: {
      bool button = (digitalRead(PIN_BUTTON) == LOW);
      long d = readDistanceCm();
      if (d < DETECT_CM) {
        if (detectStart == 0) detectStart = millis();
      } else {
        detectStart = 0;
      }
      bool present = (detectStart != 0 && millis() - detectStart >= DETECT_HOLD_MS);
      if (present || button) {
        detectStart = 0;
        setState(DETECTED);
      }
      delay(50);
      break;
    }

    case DETECTED:
      // countdown so the user can move their hands away
      if (millis() - stateStart >= COUNTDOWN_MS) setState(FOLD_RIGHT);
      break;

    case FOLD_RIGHT:
      moveWing(0, FOLD_ANGLE, FOLD_MS);
      delay(FOLD_HOLD_MS);
      moveWing(0, HOME_ANGLE, RETURN_MS);
      delay(PAUSE_MS);
      setState(FOLD_LEFT);
      break;

    case FOLD_LEFT:
      moveWing(1, FOLD_ANGLE, FOLD_MS);
      delay(FOLD_HOLD_MS);
      moveWing(1, HOME_ANGLE, RETURN_MS);
      delay(PAUSE_MS);
      setState(FOLD_BOTTOM);
      break;

    case FOLD_BOTTOM:
      moveWing(2, FOLD_ANGLE, FOLD_MS);
      delay(FOLD_HOLD_MS);
      moveWing(2, HOME_ANGLE, RETURN_MS);
      delay(PAUSE_MS);
      setState(FOLD_TOP);
      break;

    case FOLD_TOP:
      moveWing(3, FOLD_ANGLE, FOLD_MS);
      delay(FOLD_HOLD_MS);
      moveWing(3, HOME_ANGLE, RETURN_MS);
      delay(PAUSE_MS);
      setState(RESET);
      break;

    case RESET:
      for (int i = 0; i < NUM_WINGS; i++) moveWing(i, HOME_ANGLE, RETURN_MS);
      // wait until the shirt is removed before accepting a new one
      if (readDistanceCm() >= DETECT_CM) {
        Serial.println("Done. Ready for next item.");
        setState(IDLE);
      }
      delay(100);
      break;
  }
}
