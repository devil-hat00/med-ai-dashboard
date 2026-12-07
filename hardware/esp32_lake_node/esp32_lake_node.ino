/*
  MED-AI ESP32 lake monitoring demonstrator
  Libraries (Arduino Library Manager):
    - ArduinoJson
    - OneWire
    - DallasTemperature

  IMPORTANT:
  1. Analog sensor boards must NEVER drive ESP32 pins above 3.3 V.
     Use a suitable signal conditioner/divider and verify with a multimeter.
  2. Replace calibration constants with values from your own calibration procedure.
  3. DO and residual-chlorine probes often need dedicated transmitter/interface boards.
  4. This is a prototype telemetry sketch, not a certified water testing instrument.
*/
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <OneWire.h>
#include <DallasTemperature.h>

const char* WIFI_SSID = "YOUR_WIFI_NAME";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";
const char* API_URL = "http://192.168.1.10:8000/api/telemetry"; // PC/server LAN IP
const char* DEVICE_KEY = ""; // optional; set MEDAI_DEVICE_KEY on backend if using key

const int PH_PIN = 34;
const int TDS_PIN = 35;
const int TURBIDITY_PIN = 32;
const int DO_PIN = 33;
const int CHLORINE_PIN = 36; // replace this placeholder with a free ADC pin, e.g. 36
const int TEMP_PIN = 4;

const char* DEVICE_ID = "MEDAI-ESP32-LAKE-01";
const char* SITE_ID = "RJ-JPR-LAKE-01";
const char* SITE_NAME = "Demo Lake Sampling Point, Jaipur";
const float LATITUDE = 26.9124;   // replace with surveyed GPS
const float LONGITUDE = 75.7873;  // replace with surveyed GPS

OneWire oneWire(TEMP_PIN);
DallasTemperature tempSensor(&oneWire);

// Example calibration placeholders. Calibrate using known standards.
float adcVoltage(int pin) {
  uint32_t sum = 0;
  for (int i = 0; i < 20; i++) { sum += analogRead(pin); delay(5); }
  float raw = sum / 20.0;
  return raw * 3.3 / 4095.0;
}
float readPH() {
  float v = adcVoltage(PH_PIN);
  return 7.0 + (2.50 - v) * 3.5; // PLACEHOLDER slope/offset; calibrate pH 4/7/10
}
float readTDS() {
  float v = adcVoltage(TDS_PIN);
  float ec = (133.42 * v*v*v - 255.86 * v*v + 857.39 * v) * 0.5;
  return max(0.0f, ec); // approximate illustrative conversion; calibrate per board/temp
}
float readTurbidity() {
  float v = adcVoltage(TURBIDITY_PIN);
  return max(0.0f, (3.3 - v) * 3.0); // PLACEHOLDER; calibrate with turbidity standards
}
float readDO() {
  float v = adcVoltage(DO_PIN);
  return max(0.0f, v * 3.0); // PLACEHOLDER; use your DO transmitter's conversion chart
}
float readChlorine() {
  float v = adcVoltage(CHLORINE_PIN);
  return max(0.0f, v * 0.5); // PLACEHOLDER; use dedicated chlorine transmitter calibration
}
float readTemperature() {
  tempSensor.requestTemperatures();
  float t = tempSensor.getTempCByIndex(0);
  return (t < -50 || t > 100) ? 25.0 : t;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);
  tempSensor.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  Serial.print("Connecting WiFi");
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print("."); }
  Serial.println("\nWiFi connected: " + WiFi.localIP().toString());
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    StaticJsonDocument<768> doc;
    doc["device_id"] = DEVICE_ID;
    doc["site_id"] = SITE_ID;
    doc["site_name"] = SITE_NAME;
    doc["latitude"] = LATITUDE;
    doc["longitude"] = LONGITUDE;
    doc["ph"] = readPH();
    doc["tds"] = readTDS();
    doc["turbidity"] = readTurbidity();
    doc["temperature"] = readTemperature();
    doc["dissolved_oxygen"] = readDO();
    doc["chlorine"] = readChlorine();
    doc["source"] = "ESP32_SENSOR_NODE";
    doc["notes"] = "Prototype sensor reading; verify calibration and lab results";
    String body;
    serializeJson(doc, body);

    HTTPClient http;
    http.begin(API_URL);
    http.addHeader("Content-Type", "application/json");
    if (strlen(DEVICE_KEY) > 0) http.addHeader("X-Device-Key", DEVICE_KEY);
    int code = http.POST(body);
    Serial.printf("POST %d | %s\n", code, body.c_str());
    http.end();
  } else {
    Serial.println("WiFi disconnected; reconnecting...");
    WiFi.reconnect();
  }
  delay(10000); // one reading every 10 seconds for demo
}
