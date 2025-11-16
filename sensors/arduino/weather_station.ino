// weather_station.ino
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BMP280.h>
#include "DHT.h"

#define DHTPIN 2
#define DHTTYPE DHT22
#define RAINDROP_PIN 3

DHT dht(DHTPIN, DHTTYPE);
Adafruit_BMP280 bmp; // I2C
unsigned long SEND_INTERVAL_MS = 15000; // 15s
unsigned long lastSend = 0;

void setup() {
  Serial.begin(115200);
  delay(2000);
  dht.begin();
  if (!bmp.begin(0x76)) { // try 0x76 then 0x77
    Serial.println("BMP280_FAIL");
  }
  pinMode(RAINDROP_PIN, INPUT);
  Serial.println("START");
}

void loop() {
  unsigned long now = millis();
  if (now - lastSend >= SEND_INTERVAL_MS) {
    lastSend = now;
    float temp = dht.readTemperature(); // C
    float hum = dht.readHumidity();
    float pressure = bmp.readPressure() / 100.0F; // hPa
    float altitude = bmp.readAltitude(1013.25); // meters
    int rainDigital = digitalRead(RAINDROP_PIN); // 0 => water detected (often)
    // Compose CSV: timestamp_ms,temp_C,hum_pct,pressure_hPa,alt_m,rain_bool
    unsigned long ts = now + (unsigned long) (millis()/1); // approximate
    Serial.print(ts); Serial.print(",");
    Serial.print(isnan(temp) ? -999 : temp); Serial.print(",");
    Serial.print(isnan(hum) ? -999 : hum); Serial.print(",");
    Serial.print(isnan(pressure) ? -999 : pressure); Serial.print(",");
    Serial.print(isnan(altitude) ? -999 : altitude); Serial.print(",");
    Serial.println(rainDigital);
  }
  // small delay while other tasks occur
  delay(200);
}
