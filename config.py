from pathlib import Path

# Execution settings
GENERATE_PLOTS = True
EXPORT_TABLES = True

# Output directories
BASE_DIR = Path(__file__).resolve().parent

RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"
TABLES_DIR = RESULTS_DIR / "tables"

# Environment categories
ENVIRONMENTS = ["Indoor", "Outdoor"]

SPEEDTEST_METRICS = {
    "download_mbps": "Download speed [Mbps]",
    "upload_mbps": "Upload speed [Mbps]",
    "ping_ms": "Ping [ms]",
    "jitter_ms": "Jitter [ms]",
    "download_latency_ms": "Download latency [ms]",
    "upload_latency_ms": "Upload latency [ms]",
    "packet_loss_pct": "Packet loss [%]"
}

LTE_PRIMARY_METRICS = {
    "rsrp_dbm": "RSRP [dBm]",
    "rsrq_db": "RSRQ [dB]",
    "rssi_dbm": "RSSI [dBm]",
    "snr_db": "SNR [dB]",
    "cqi": "CQI",
    "bandwidth_mhz": "Bandwidth [MHz]",
    "timing_advance": "Timing advance",
    "ta_distance_m": "Estimated distance [m]"
}

LTE_SECONDARY_METRICS = {
    "rsrp_dbm": "RSRP [dBm]",
    "rsrq_db": "RSRQ [dB]",
    "rssi_dbm": "RSSI [dBm]",
    "bandwidth_mhz": "Bandwidth [MHz]"
}

NR_METRICS = {
    "ss_rsrp_dbm": "SS-RSRP [dBm]",
    "ss_rsrq_db": "SS-RSRQ [dB]",
    "ss_snr_db": "SS-SNR [dB]",
    "bandwidth_mhz": "Bandwidth [MHz]"
}

SNAPSHOT_METRICS = {
    "lte_carriers": "LTE carrier count",
    "nr_carriers": "NR carrier count",
    "total_carriers": "Total carrier count",
    "lte_bandwidth_mhz": "LTE bandwidth [MHz]",
    "nr_bandwidth_mhz": "NR bandwidth [MHz]",
    "total_bandwidth_mhz": "Total bandwidth [MHz]"
}

CORRELATION_PAIRS = [
    ("cqi", "download_mbps"),
    ("snr_db", "download_mbps"),
    ("rsrp_dbm", "download_mbps"),
    ("rsrp_dbm", "upload_mbps"),
    ("rsrp_dbm", "upload_latency_ms"),
    ("snr_db", "cqi"),
    ("ss_rsrp_dbm", "download_mbps"),
    ("ss_rsrp_dbm", "upload_mbps"),
    ("ta_distance_m", "rsrp_dbm"),
    ("total_bandwidth_mhz", "download_mbps"),
    ("total_bandwidth_mhz", "packet_loss_pct"),
    ("total_carriers", "download_mbps")
]

METRIC_LABELS = {
    **SPEEDTEST_METRICS,
    **LTE_PRIMARY_METRICS,
    **NR_METRICS,
    **SNAPSHOT_METRICS,
    "rsrp_dbm": "LTE RSRP [dBm]",
    "rsrq_db": "LTE RSRQ [dB]",
    "snr_db": "LTE SNR [dB]",
    "cqi": "LTE CQI",
    "ss_rsrp_dbm": "NR SS-RSRP [dBm]",
    "ss_rsrq_db": "NR SS-RSRQ [dB]",
    "ss_snr_db": "NR SS-SNR [dB]"
}