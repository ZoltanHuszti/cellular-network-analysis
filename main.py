#from importer import import_json
import analysis
from pathlib import Path
from database import get_connection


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
                xlabel="Environment",
                point_label="Location mean",
                mean_label="Mean of location means",
                location_weighted=True
            )

        correlation_pairs = [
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

        metric_labels = {
            **speedtest_metrics,
            **lte_primary_metrics,
            **nr_metrics,
            **snapshot_metrics
        }

        metric_labels.update({
            "rsrp_dbm": "LTE RSRP [dBm]",
            "rsrq_db": "LTE RSRQ [dB]",
            "snr_db": "LTE SNR [dB]",
            "cqi": "LTE CQI",
            "ss_rsrp_dbm": "NR SS-RSRP [dBm]",
            "ss_rsrq_db": "NR SS-RSRQ [dB]",
            "ss_snr_db": "NR SS-SNR [dB]"
        })

        correlation_df = analysis.prepare_correlation_data(
            df,
            lte_primary,
            nr,
            snapshot_df
        )

        # for x_metric, y_metric in correlation_pairs:

        #     analysis.plot_correlation_scatter(
        #         correlation_df,
        #         x_metric,
        #         y_metric,
        #         metric_labels[x_metric],
        #         metric_labels[y_metric],
        #         Path("results/figures/correlation/scatter")
        #     )

        sensitivity_df = analysis.calculate_correlation_sensitivity(
            correlation_df,
            correlation_pairs
        )

        sensitivity_dir = Path(
            "results/figures/correlation/sensitivity"
        )

        for method in ["pearson", "spearman"]:

            analysis.plot_sensitivity_heatmap(
                sensitivity_df,
                method,
                metric_labels,
                sensitivity_dir
            )

            analysis.plot_correlation_stability(
                sensitivity_df,
                method,
                metric_labels,
                sensitivity_dir
            )

    finally:
        conn.close()


if __name__ == "__main__":
    main()