void setup() {
  Serial.begin(9600);
  pinMode(53, OUTPUT);  // set pin 53 as output
}

void loop() {
  if (Serial.available() > 0) {
    char c = Serial.read();
    if (c == 'G') {
      digitalWrite(53, HIGH);   // turn pin 53 on
      delay(3000);              // keep it on for 3 seconds
      digitalWrite(53, LOW);    // then turn it off
    }
  }
}
