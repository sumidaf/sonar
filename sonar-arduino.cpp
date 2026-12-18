#include <Servo.h>

Servo myServo;

const int trigPin = 8;
const int echoPin = 9;
const int servoPin = 11;

long duration;

void setup() {
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  Serial.begin(9600);
  myServo.attach(servoPin);
}

void loop() {
  for (int i = 15; i <= 165; i++) {
    myServo.write(i);
    delay(30);
    duration = medirTempoResposta();
    Serial.print(i);
    Serial.print(",");
    Serial.println(duration);
  }
  for (int i = 165; i > 15; i--) {
    myServo.write(i);
    delay(30);
    duration = medirTempoResposta();
    Serial.print(i);
    Serial.print(",");
    Serial.println(duration);
  }
}

long medirTempoResposta() {
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  return duration = pulseIn(echoPin, HIGH, 30000); // 30 ms
}