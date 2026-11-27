INSERT INTO vehicles (vin, model) VALUES
    ('1HGCM82633A004352', 'ESP32 Test Bench'),
    ('JH4KA8260MC000001', 'Demo Sedan');

INSERT INTO telemetry (vehicle_id, ignition, speed_kmh, rpm, throttle) VALUES
    (1, false, 0.0, 0, 0.0),
    (1, true, 0.0, 850, 0.0),
    (1, true, 42.5, 2100, 23.0),
    (2, false, 0.0, 0, 0.0);
