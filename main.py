#from importer import import_json
from database import get_connection
import analysis

def main():
    conn = get_connection()

    try:
        df = analysis.load_speedtests(conn)

        locations = [
            row["name"]
            for row in conn.execute(
                "SELECT name FROM Location ORDER BY name"
            )
        ]

        speedtest_metrics = {
                    "download_mbps": "Download speed [Mbps]",
                    "upload_mbps": "Upload speed [Mbps]",
                    "ping_ms": "Ping [ms]",
                    "jitter_ms": "Jitter [ms]",
                    "download_latency_ms": "Download latency [ms]",
                    "upload_latency_ms": "Upload latency [ms]",
                    "packet_loss_pct": "Packet loss [%]"
                }

        radio_df = analysis.load_radio_measurements(conn)

        lte_primary, lte_secondary, nr = analysis.split_radio_measurements(radio_df)

        lte_primary_metrics = {
            "rsrp_dbm": "RSRP [dBm]",
            "rsrq_db": "RSRQ [dB]",
            "rssi_dbm": "RSSI [dBm]",
            "snr_db": "SNR [dB]",
            "cqi": "CQI",
            "bandwidth_mhz": "Bandwidth [MHz]",
            "timing_advance": "Timing advance",
            "ta_distance_m": "Estimated distance [m]"
        }

        lte_secondary_metrics = {
            "rsrp_dbm": "RSRP [dBm]",
            "rsrq_db": "RSRQ [dB]",
            "rssi_dbm": "RSSI [dBm]",
            "bandwidth_mhz": "Bandwidth [MHz]"
        }

        nr_metrics = {
            "ss_rsrp_dbm": "SS-RSRP [dBm]",
            "ss_rsrq_db": "SS-RSRQ [dB]",
            "ss_snr_db": "SS-SNR [dB]",
            "bandwidth_mhz": "Bandwidth [MHz]"
        }

        analysis.generate_plots(
            df, speedtest_metrics, "speedtest", locations
        )

        analysis.generate_plots(
            lte_primary, lte_primary_metrics, "lte_primary", locations
        )

        analysis.generate_plots(
            lte_secondary, lte_secondary_metrics, "lte_secondary", locations
        )

        analysis.generate_plots(
            nr, nr_metrics, "nr", locations
        )

    finally:
        conn.close()


if __name__ == "__main__":
    main()