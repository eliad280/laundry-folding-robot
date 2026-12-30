// Finds the real angle range of one servo. Detach the servo arm from the wing first.
// Serial Monitor at 9600: type an angle from 0 to 180 and press Enter.
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);
const int CHANNEL = 0;       // PCA9685 channel of the servo under test
const int SERVO_MIN = 102;   // pulse for 0 degrees (about 500 us)
const int SERVO_MAX = 512;   // pulse for 180 degrees (about 2500 us)

void moveTo(int angle) {
  pwm.setPWM(CHANNEL, 0, map(angle, 0, 180, SERVO_MIN, SERVO_MAX));
  Serial.print("Angle: ");
  Serial.println(angle);
}

void setup() {
  Serial.begin(9600);
  pwm.begin();
  pwm.setPWMFreq(50);
  Serial.println("Type an angle from 0 to 180");
  moveTo(90);   // start in the middle
}

void loop() {
  if (Serial.available() == 0) return;
  String line = Serial.readStringUntil('\n');
  line.trim();
  if (line.length() == 0) return;
  int angle = line.toInt();
  if (angle < 0 || angle > 180 || (angle == 0 && line != "0")) {
    Serial.println("Please type a number from 0 to 180");
    return;
  }
  moveTo(angle);
}
