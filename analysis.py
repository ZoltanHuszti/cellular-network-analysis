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
    title: str
) -> None:

    means = summary[metric]["mean"]
    stds = summary[metric]["std"]
    counts = summary[metric]["count"]

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, location in enumerate(means.index):

        if counts[location] == 0:
            ax.text(
                i, 0.03, "No data",
                transform=ax.get_xaxis_transform(),
                ha="center"
            )
            continue

        ax.bar(
            i,
            means[location],
            yerr=(
                stds[location]
                if counts[location] > 1
                else None
            ),
            capsize=5,
            color="tab:blue"
        )

        if means[location] == 0:
            ax.plot(i, 0, "o", color="tab:blue")

    labels = [
        f"{location}\n(n={counts[location]})"
        for location in means.index
    ]

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)

    ax.set_ylabel(ylabel)
    ax.set_xlabel("Location")
    ax.set_title(f"{title}\nMean ± sample standard deviation")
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


def plot_individual_measurements(
    df: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str
) -> None:

    fig, ax = plt.subplots(figsize=(10, 6))

    groups = df.groupby("location")
    labels = []

    for i, (location, group) in enumerate(groups):

        values = group[metric].dropna()
        count = len(values)

        labels.append(f"{location}\n(n={count})")

        if count == 0:
            ax.text(
                i, 0.03, "No data",
                transform=ax.get_xaxis_transform(),
                ha="center"
            )
            continue

        # Individual measurements
        positions = [
            i + (j - (count - 1) / 2) * 0.06
            for j in range(count)
        ]

        ax.scatter(
            positions,
            values,
            color="tab:blue",
            alpha=0.8,
            zorder=3
        )

        # Mean
        ax.hlines(
            values.mean(),
            i - 0.2,
            i + 0.2,
            color="tab:red",
            linewidth=2,
            zorder=4
        )

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)

    ax.set_xlabel("Location")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.3)

    ax.scatter([], [], color="tab:blue",
               label="Individual measurement")

    ax.plot([], [], color="tab:red",
            label="Mean")

    ax.legend()

    fig.tight_layout()

    output_dir = Path("results/figures")
    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{metric}_individual.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)