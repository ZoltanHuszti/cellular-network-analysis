import sqlite3
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

from database import get_connection


def load_speedtests(conn: sqlite3.Connection) -> pd.DataFrame:

    query = """
        SELECT
            l.name AS location,
            l.environment,
            l.city,
            l.country,
            s.*
        FROM Speedtest AS s
        JOIN MeasurementSession AS ms
            ON s.session_id = ms.session_id
        JOIN Location AS l
            ON ms.location_id = l.location_id
        ORDER BY s.measured_at
    """

    return pd.read_sql_query(query, conn)


def summarize_speedtests(df: pd.DataFrame) -> pd.DataFrame:

    metrics = [
        "download_mbps",
        "upload_mbps",
        "ping_ms",
        "jitter_ms",
        "download_latency_ms",
        "upload_latency_ms",
        "packet_loss_pct"
    ]

    return df.groupby("location")[metrics].agg(
        ["count", "mean", "median", "std", "min", "max"]
    )


def plot_metric(
    summary: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str) -> None:

    means = summary[metric]["mean"]
    stds = summary[metric]["std"]

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.bar(
        means.index,
        means,
        yerr=stds,
        capsize=5
    )

    ax.set_ylabel(ylabel)
    ax.set_xlabel("Location")
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

    output_dir = Path("results/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{metric}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)