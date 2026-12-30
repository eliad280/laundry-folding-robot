// Moves one PCA9685 channel at a time and prints which one should be moving.
// Run it with the servo arms detached from the wings.
#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);
const int SERVO_MIN = 102;
const int SERVO_MAX = 512;
const char* NAMES[] = {"right", "left", "bottom", "middle"};

void writeAngle(int ch, int angle) {
  pwm.setPWM(ch, 0, map(angle, 0, 180, SERVO_MIN, SERVO_MAX));
}

void setup() {
  Serial.begin(9600);
  pwm.begin();
  pwm.setPWMFreq(50);
}

void loop() {
  for (int ch = 0; ch < 4; ch++) {
    Serial.print("Moving channel ");
    Serial.print(ch);
    Serial.print(" (");
    Serial.print(NAMES[ch]);
    Serial.println(")");
    for (int i = 0; i < 3; i++) {
      writeAngle(ch, 60);
      delay(600);
      writeAngle(ch, 120);
      delay(600);
    }
    delay(1500);
  }
}
