/*
  Elbow Gesture Activated Lighting System
  Arduino Nano Code
  
  Receives elbow angle from Python via Serial and controls RGB LEDs:
    - Green  → Low angle   (< 100 degrees)
    - Blue   → Medium angle (100–160 degrees)
    - Red    → High angle  (> 160 degrees)

  Wiring:
    Red LED   → Pin 11 (with 220Ω resistor)
    Green LED → Pin 12 (with 220Ω resistor)
    Blue LED  → Pin 13 (with 220Ω resistor)
    All LED cathodes → GND
*/

int redLED   = 11;
int greenLED = 12;
int blueLED  = 13;

void setup() {
  pinMode(redLED,   OUTPUT);
  pinMode(greenLED, OUTPUT);
  pinMode(blueLED,  OUTPUT);
  Serial.begin(9600);
  
  // Startup test: blink all LEDs once
  digitalWrite(redLED,   HIGH); delay(300);
  digitalWrite(redLED,   LOW);
  digitalWrite(greenLED, HIGH); delay(300);
  digitalWrite(greenLED, LOW);
  digitalWrite(blueLED,  HIGH); delay(300);
  digitalWrite(blueLED,  LOW);
}

void loop() {
  if (Serial.available() > 0) {
    String received = Serial.readStringUntil('\n');
    received.trim();
    
    // Strip leading '$' if present
    if (received.startsWith("$")) {
      received = received.substring(1);
    }

    int angle = received.toInt();
    Serial.print("Received angle: ");
    Serial.println(angle);

    if (angle > 160) {
      // High angle → Red LED
      digitalWrite(redLED,   HIGH);
      digitalWrite(greenLED, LOW);
      digitalWrite(blueLED,  LOW);

    } else if (angle >= 100 && angle <= 160) {
      // Medium angle → Blue LED
      digitalWrite(redLED,   LOW);
      digitalWrite(greenLED, LOW);
      digitalWrite(blueLED,  HIGH);

    } else {
      // Low angle → Green LED
      digitalWrite(redLED,   LOW);
      digitalWrite(greenLED, HIGH);
      digitalWrite(blueLED,  LOW);
    }
  }
}
