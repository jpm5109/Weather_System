#!/usr/bin/env python3
"""Serial simulator: write CSV lines to stdout or to a pseudo-serial port.

By default this prints CSV lines to stdout (can be piped to a file or socat).
Format: ts_ms,temp,hum,pressure,altitude,rain
"""
import time
import random
import argparse

def generate_line():
    ts_ms = int(time.time()*1000)
    temp = round(20 + random.uniform(-5, 5), 2)
    hum = round(55 + random.uniform(-20, 20), 2)
    press = round(1013 + random.uniform(-10, 10), 2)
    alt = round(10 + random.uniform(-5, 5), 2)
    rain = 1 if random.random() < 0.05 else 0
    return f"{ts_ms},{temp},{hum},{press},{alt},{rain}\n"

def main(interval):
    while True:
        print(generate_line(), end="", flush=True)
        time.sleep(interval)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("-i", "--interval", type=float, default=15.0, help="seconds between lines")
    args = p.parse_args()
    main(args.interval)
