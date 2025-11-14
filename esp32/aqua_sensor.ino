#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>

const char* ssid = "YOUR_WIFI_SSID";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverURL = "http://your-backend-url:8000/ingest/sensor-data";

// Sensor pins
#define PH_PIN A0
#define TURBIDITY_PIN A1
#define TEMP_PIN A2
#define FLOW_PIN A3

String nodeId = "ESP32_001";
float latitude = -3.3896;
float longitude = 29.3644;

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }
  Serial.println("Connected to WiFi");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    // Read sensors
    float ph = readPH();
    float turbidity = readTurbidity();
    float temperature = readTemperature();
    float flowRate = readFlowRate();
    
    // Create JSON payload
    DynamicJsonDocument doc(1024);
    doc["node_id"] = nodeId;
    doc["location"][0] = latitude;
    doc["location"][1] = longitude;
    doc["ph"] = ph;
    doc["turbidity"] = turbidity;
    doc["temperature"] = temperature;
    doc["flow_rate"] = flowRate;
    doc["timestamp"] = millis();
    doc["critical"] = (ph < 5 || ph > 9 || turbidity > 50);
    
    String jsonString;
    serializeJson(doc, jsonString);
    
    // Send to backend
    HTTPClient http;
    http.begin(serverURL);
    http.addHeader("Content-Type", "application/json");
    
    int httpResponseCode = http.POST(jsonString);
    if (httpResponseCode > 0) {
      Serial.println("Data sent successfully");
    } else {
      Serial.println("Error sending data");
    }
    http.end();
  }
  
  delay(5000); // Send every 5 seconds
}

float readPH() {
  int sensorValue = analogRead(PH_PIN);
  return 7.0 + (sensorValue - 512) * 0.01; // Convert to pH
}

float readTurbidity() {
  int sensorValue = analogRead(TURBIDITY_PIN);
  return sensorValue * 0.1; // Convert to NTU
}

float readTemperature() {
  int sensorValue = analogRead(TEMP_PIN);
  return (sensorValue * 0.1) + 15; // Convert to Celsius
}

float readFlowRate() {
  int sensorValue = analogRead(FLOW_PIN);
  return sensorValue * 0.05; // Convert to L/s
}
