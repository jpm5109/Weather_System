import os
import tempfile
import importlib
import json

import pytest

def test_sensor_api_latest_and_history(tmp_path, monkeypatch):
    # Use a temporary DB path to avoid touching repo data
    db_path = tmp_path / "test_sensor.db"
    monkeypatch.setenv('SENSOR_DB', str(db_path))

    # Import the service module after env var set
    svc = importlib.import_module('sensors.sensor_service')

    # Initialize DB and insert a few rows
    svc.init_db()
    svc.insert_row(1600000000000, 22.5, 50.0, 1012.3, 12.0, 0)
    svc.insert_row(1600000005000, 23.1, 49.0, 1011.8, 12.1, 0)

    client = svc.app.test_client()

    # Latest
    rv = client.get('/sensor/latest')
    assert rv.status_code == 200
    data = rv.get_json()
    assert 'temp_c' in data and 'humidity' in data

    # History
    rv2 = client.get('/sensor/history?limit=10')
    assert rv2.status_code == 200
    hist = rv2.get_json()
    assert isinstance(hist, list)
    assert len(hist) >= 2
    assert 'ts_ms' in hist[0]
