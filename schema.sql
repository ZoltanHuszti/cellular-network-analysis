-- Schema v2: execute on an empty database.
-- ping_ms and jitter_ms are idle measurements; missing values remain NULL.
-- Preserve reported SNR and NR SS/CSI values separately from SINR.

PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;

CREATE TABLE Location (
    location_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    environment TEXT CHECK (environment IN ('Indoor', 'Outdoor')),
    city TEXT,
    country TEXT,
    latitude REAL CHECK (latitude BETWEEN -90 AND 90),
    longitude REAL CHECK (longitude BETWEEN -180 AND 180),
    description TEXT
);

CREATE TABLE MeasurementSession (
    session_id INTEGER PRIMARY KEY,
    location_id INTEGER NOT NULL,
    started_at TEXT NOT NULL,
    notes TEXT,
    ended_at TEXT,
    operator TEXT,
    device_model TEXT,
    mobility_state TEXT,
    FOREIGN KEY (location_id) REFERENCES Location(location_id)
);

CREATE TABLE Speedtest (
    speedtest_id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    measured_at TEXT NOT NULL,
    download_mbps REAL NOT NULL CHECK (download_mbps >= 0),
    upload_mbps REAL NOT NULL CHECK (upload_mbps >= 0),
    ping_ms REAL CHECK (ping_ms >= 0),
    idle_latency_min_ms REAL CHECK (idle_latency_min_ms >= 0),
    idle_latency_max_ms REAL CHECK (idle_latency_max_ms >= 0),
    jitter_ms REAL CHECK (jitter_ms >= 0),
    download_latency_ms REAL CHECK (download_latency_ms >= 0),
    download_latency_min_ms REAL CHECK (download_latency_min_ms >= 0),
    download_latency_max_ms REAL CHECK (download_latency_max_ms >= 0),
    download_jitter_ms REAL CHECK (download_jitter_ms >= 0),
    upload_latency_ms REAL CHECK (upload_latency_ms >= 0),
    upload_latency_min_ms REAL CHECK (upload_latency_min_ms >= 0),
    upload_latency_max_ms REAL CHECK (upload_latency_max_ms >= 0),
    upload_jitter_ms REAL CHECK (upload_jitter_ms >= 0),
    download_data_mb REAL CHECK (download_data_mb >= 0),
    upload_data_mb REAL CHECK (upload_data_mb >= 0),
    packet_loss_pct REAL CHECK (packet_loss_pct BETWEEN 0 AND 100),
    ookla_test_id TEXT,
    server_name TEXT,
    server_city TEXT,
    connection_type TEXT,
    connection_mode TEXT,
    source_file TEXT,
    FOREIGN KEY (session_id) REFERENCES MeasurementSession(session_id)
);

CREATE TABLE RadioSnapshot (
    snapshot_id INTEGER PRIMARY KEY,
    session_id INTEGER NOT NULL,
    captured_at TEXT NOT NULL,
    notes TEXT,
    network_mode TEXT,
    operator_name TEXT,
    mcc TEXT,
    mnc TEXT,
    reported_bandwidth TEXT,
    source_file TEXT,
    FOREIGN KEY (session_id) REFERENCES MeasurementSession(session_id)
);

CREATE TABLE RadioCarrier (
    carrier_id INTEGER PRIMARY KEY,
    snapshot_id INTEGER NOT NULL,
    technology TEXT NOT NULL CHECK (technology IN ('LTE', 'NR')),
    band TEXT,
    pci INTEGER CHECK (pci >= 0),
    rsrp_dbm REAL,
    rsrq_db REAL,
    sinr_db REAL,
    rssi_dbm REAL,
    snr_db REAL,
    arfcn INTEGER CHECK (arfcn >= 0),
    bandwidth_mhz REAL CHECK (bandwidth_mhz >= 0),
    band_name TEXT,
    cell_id INTEGER CHECK (cell_id >= 0),
    enodeb_id INTEGER CHECK (enodeb_id >= 0),
    gnodeb_id INTEGER CHECK (gnodeb_id >= 0),
    local_cell_id INTEGER CHECK (local_cell_id >= 0),
    tac INTEGER CHECK (tac >= 0),
    cqi INTEGER CHECK (cqi BETWEEN 0 AND 15),
    timing_advance INTEGER CHECK (timing_advance >= 0),
    ta_distance_m REAL CHECK (ta_distance_m >= 0),
    ss_rsrp_dbm REAL,
    ss_rsrq_db REAL,
    ss_snr_db REAL,
    csi_rsrp_dbm REAL,
    csi_rsrq_db REAL,
    csi_snr_db REAL,
    carrier_role TEXT,
    FOREIGN KEY (snapshot_id) REFERENCES RadioSnapshot(snapshot_id)
);

CREATE INDEX IF NOT EXISTS idx_session_location ON MeasurementSession(location_id, started_at);
CREATE INDEX IF NOT EXISTS idx_speedtest_session ON Speedtest(session_id, measured_at);
CREATE INDEX IF NOT EXISTS idx_snapshot_session ON RadioSnapshot(session_id, captured_at);
CREATE INDEX IF NOT EXISTS idx_carrier_snapshot ON RadioCarrier(snapshot_id);
CREATE UNIQUE INDEX IF NOT EXISTS idx_speedtest_ookla ON Speedtest(ookla_test_id);

PRAGMA user_version = 2;
COMMIT;
PRAGMA foreign_key_check;
