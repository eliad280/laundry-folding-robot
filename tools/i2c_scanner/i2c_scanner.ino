// Lists the I2C devices the Arduino can see. The PCA9685 should answer at 0x40.
#include <Wire.h>

void setup() {
  Wire.begin();
  Serial.begin(9600);
}

void loop() {
  int found = 0;
  for (byte a = 8; a < 120; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) {
      Serial.print("Found 0x");
      Serial.println(a, HEX);
      found++;
    }
  }
  if (found == 0) Serial.println("Nothing found");
  delay(2000);
}
