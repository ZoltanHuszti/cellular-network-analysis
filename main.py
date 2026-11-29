#from importer import import_json
from database import get_connection, get_columns
from analysis import (load_speedtests, summarize_speedtests, 
                      plot_metric, plot_individual_measurements)

def main():
    conn = get_connection()

    try:
        df = load_speedtests(conn)
        summary = summarize_speedtests(df)

        print(summary.round(2))

        metrics = {
            "download_mbps": "Download speed [Mbps]",
            "upload_mbps": "Upload speed [Mbps]",
            "ping_ms": "Ping [ms]",
            "jitter_ms": "Jitter [ms]",
            "download_latency_ms": "Download latency [ms]",
            "upload_latency_ms": "Upload latency [ms]",
            "packet_loss_pct": "Packet loss [%]"
        }

        for metric, ylabel in metrics.items():
            plot_metric(
                summary,
                metric,
                ylabel,
                f"Average {ylabel.split(' [')[0].lower()} by location"
            )

            plot_individual_measurements(
                df,
                metric,
                ylabel,
                f"Individual {ylabel.split(' [')[0].lower()} measurements"
            )

    finally:
        conn.close()


if __name__ == "__main__":
    main()