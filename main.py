#from importer import import_json
from database import get_connection
import analysis

def main():

    GENERATE_PLOTS = False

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

        snapshot_df = analysis.summarize_snapshots(radio_df)

        snapshot_metrics = {
            "lte_carriers": "LTE carrier count",
            "nr_carriers": "NR carrier count",
            "total_carriers": "Total carrier count",
            "lte_bandwidth_mhz": "LTE bandwidth [MHz]",
            "nr_bandwidth_mhz": "NR bandwidth [MHz]",
            "total_bandwidth_mhz": "Total bandwidth [MHz]"
        }

        if GENERATE_PLOTS:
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

            analysis.generate_plots(
                snapshot_df,
                snapshot_metrics,
                "carrier_aggregation",
                locations
            )

            analysis.generate_plots(
                df,
                speedtest_metrics,
                "environment/speedtest",
                groups=["Indoor", "Outdoor"],
                group_by="environment",
                xlabel="Environment"
            )

            environments = ["Indoor", "Outdoor"]

            analysis.generate_plots(
                lte_primary,
                lte_primary_metrics,
                "environment/lte_primary",
                groups=environments,
                group_by="environment",
                xlabel="Environment"
            )

            analysis.generate_plots(
                lte_secondary,
                lte_secondary_metrics,
                "environment/lte_secondary",
                groups=environments,
                group_by="environment",
                xlabel="Environment"
            )

            analysis.generate_plots(
                nr,
                nr_metrics,
                "environment/nr",
                groups=environments,
                group_by="environment",
                xlabel="Environment"
            )

            analysis.generate_plots(
                snapshot_df,
                snapshot_metrics,
                "environment/carrier_aggregation",
                groups=environments,
                group_by="environment",
                xlabel="Environment"
            )

            location_means = analysis.calculate_location_means(
                df,
                list(speedtest_metrics.keys())
            )

            analysis.generate_plots(
                location_means,
                speedtest_metrics,
                "environment/location_weighted/speedtest",
                groups=["Indoor", "Outdoor"],
                group_by="environment",
                xlabel="Environment"
            )

            analysis.generate_plots(
                location_means,
                speedtest_metrics,
                "environment/location_weighted/speedtest",
                groups=["Indoor", "Outdoor"],
                group_by="environment",
                xlabel="Environment",
                point_label="Location mean",
                mean_label="Mean of location means",
                location_weighted=True
            )

    finally:
        conn.close()


if __name__ == "__main__":
    main()