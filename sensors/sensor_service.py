#!/usr/bin/env python3
"""Sensor service: read serial (or simulator) and expose a small Flask API.

Stores readings in SQLite at sensors/data/sensor_data.db by default.
"""
import os
import time
import threading
import sqlite3
from datetime import datetime
from flask import Flask, jsonify, request
import serial
import serial.tools.list_ports
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("SENSOR_DB", "sensors/data/sensor_data.db")
SERIAL_PORT = os.getenv("SENSOR_SERIAL_PORT", "")  # e.g. /dev/ttyUSB0 or blank for auto-detect
BAUDRATE = int(os.getenv("SENSOR_BAUD", "115200"))
SIMULATOR = os.getenv("SENSOR_SIMULATOR", "0") == "1"

os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
      CREATE TABLE IF NOT EXISTS sensor_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_utc TEXT,
        ts_ms INTEGER,
        temp_c REAL,
        humidity REAL,
        pressure_hpa REAL,
        altitude_m REAL,
        rain INTEGER
      )
    ''')
    conn.commit()
    conn.close()

def insert_row(ts_ms, temp, hum, press, alt, rain):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts_utc = datetime.utcnow().isoformat()
    c.execute('''
      INSERT INTO sensor_data (ts_utc, ts_ms, temp_c, humidity, pressure_hpa, altitude_m, rain)
      VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (ts_utc, ts_ms, temp, hum, press, alt, rain))
    conn.commit()
    conn.close()

def find_serial_port():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        # You can add heuristics here
        if "USB" in p.description or "CDC" in p.description or "Arduino" in p.description:
            return p.device
    return None

def serial_reader_loop(port, baud):
    if port is None:
        print("No serial port found. Exiting reader loop.")
        return
    try:
        ser = serial.Serial(port, baud, timeout=2)
        print(f"Opened serial {port} @ {baud}")
    except Exception as e:
        print("Serial open error:", e)
        return
    while True:
        try:
            line = ser.readline().decode('utf-8', errors='replace').strip()
            if not line:
                continue
            # skip known markers
            if line == "START" or line == "BMP280_FAIL":
                print("Serial: ", line)
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) < 6:
                print("Bad line:", line)
                continue
            ts_ms = int(parts[0]) if parts[0].isdigit() else int(time.time()*1000)
            temp = float(parts[1]); hum = float(parts[2])
            press = float(parts[3]); alt = float(parts[4]); rain = int(parts[5])
            insert_row(ts_ms, temp, hum, press, alt, rain)
            print(f"Saved row: temp={temp}C hum={hum}% press={press}hPa rain={rain}")
        except Exception as ex:
            print("Serial read parse error:", ex)
            time.sleep(0.5)

# Minimal simulator (if environment variable set) writes fake rows to DB
def simulator_loop():
    import random
    while True:
        ts_ms = int(time.time()*1000)
        temp = 20 + random.uniform(-5, 5)
        hum = 55 + random.uniform(-20, 20)
        press = 1013 + random.uniform(-10, 10)
        alt = 10 + random.uniform(-5, 5)
        rain = 1 if random.random() < 0.05 else 0
        insert_row(ts_ms, temp, hum, press, alt, rain)
        print("Simulator saved row")
        time.sleep(15)

app = Flask(__name__)

@app.route("/sensor/latest")
def sensor_latest():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT ts_utc, ts_ms, temp_c, humidity, pressure_hpa, altitude_m, rain FROM sensor_data ORDER BY id DESC LIMIT 1")
    row = c.fetchone()
    conn.close()
    if not row:
        return jsonify({"ok": False, "message": "no-data"}), 404
    keys = ["ts_utc", "ts_ms", "temp_c", "humidity", "pressure_hpa", "altitude_m", "rain"]
    return jsonify(dict(zip(keys, row)))

@app.route("/sensor/history")
def sensor_history():
    limit = int(request.args.get("limit", 100))
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT ts_utc, ts_ms, temp_c, humidity, pressure_hpa, altitude_m, rain FROM sensor_data ORDER BY id DESC LIMIT ?", (limit,))
    rows = c.fetchall()
    conn.close()
    keys = ["ts_utc", "ts_ms", "temp_c", "humidity", "pressure_hpa", "altitude_m", "rain"]
    result = [dict(zip(keys, r)) for r in rows]
    return jsonify(result)

if __name__ == "__main__":
    init_db()
    if SIMULATOR:
        t = threading.Thread(target=simulator_loop, daemon=True)
        t.start()
    else:
        port = SERIAL_PORT or find_serial_port()
        t = threading.Thread(target=serial_reader_loop, args=(port, BAUDRATE), daemon=True)
        t.start()
    # run flask on port 5050 bound to localhost
    app.run(host="127.0.0.1", port=5050, debug=False)
