# Sensors subsystem (MVP)

This folder contains an MVP sensor stack for a simple weather station:

- Arduino sketch: `arduino/weather_station.ino` — collects sensors and prints CSV lines over Serial.
- Sensor service: `sensor_service.py` — reads serial (or runs a simulator), stores readings to SQLite (`sensors/data/sensor_data.db`) and exposes a tiny Flask API:
  - `GET /sensor/latest` — returns latest reading
  - `GET /sensor/history?limit=100` — returns recent readings
- Simulator: `serial_simulator.py` — prints fake CSV sensor lines to stdout (useful for piping into `socat` or testing).

Quick start (simulator):

1. Install dev deps:

   pip install flask pyserial python-dotenv

2. Run the service in simulator mode:

   SENSOR_SIMULATOR=1 python sensors/sensor_service.py

3. Query latest reading:

   curl http://127.0.0.1:5050/sensor/latest

Using real hardware:

1. Set `SENSOR_SERIAL_PORT` to the device path (e.g., `/dev/ttyUSB0`) or leave blank to auto-detect.
2. Run the service:

   python sensors/sensor_service.py

Simulator note: You can pipe `serial_simulator.py` into a pseudo-tty using `socat` if you want to emulate a serial device for the service.
