CREATE TABLE vehicles (
    id          SERIAL PRIMARY KEY,
    vin         CHAR(17) NOT NULL UNIQUE,
    model       TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE telemetry (
    id          BIGSERIAL PRIMARY KEY,
    vehicle_id  INT NOT NULL REFERENCES vehicles(id) ON DELETE CASCADE,
    ignition    BOOLEAN NOT NULL,
    speed_kmh   NUMERIC(5,1) NOT NULL CHECK (speed_kmh >= 0),
    rpm         INT NOT NULL CHECK (rpm >= 0),
    throttle    NUMERIC(4,1) NOT NULL CHECK (throttle BETWEEN 0 AND 100),
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_telemetry_vehicle_time ON telemetry (vehicle_id, recorded_at DESC);
