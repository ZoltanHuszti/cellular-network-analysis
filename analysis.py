import sqlite3
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt

from database import get_connection


def summarize_measurements(
    df: pd.DataFrame,
    metrics: list[str],
    group_by: str = "location"
) -> pd.DataFrame:

    return df.groupby(group_by)[metrics].agg(
        ["count", "mean", "median", "std", "min", "max"]
    )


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
    title: str,
    output_dir: Path,
    plot_type: str = "bar",
    locations: list[str] | None = None
) -> None:

    if locations is not None:
        summary = summary.reindex(locations)

    means = summary[metric]["mean"]
    stds = summary[metric]["std"]
    counts = summary[metric]["count"].fillna(0).astype(int)

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, location in enumerate(means.index):

        if counts[location] == 0:
            ax.text(
                i, 0.03, "No data",
                transform=ax.get_xaxis_transform(),
                ha="center"
            )
            continue

        error = stds[location] if counts[location] > 1 else None

        if plot_type == "errorbar":
            ax.errorbar(
                i,
                means[location],
                yerr=error,
                fmt="o",
                capsize=5,
                color="tab:blue"
            )

        elif plot_type == "bar":
            ax.bar(
                i,
                means[location],
                yerr=error,
                capsize=5,
                color="tab:blue"
            )

            if means[location] == 0:
                ax.plot(i, 0, "o", color="tab:blue")

        else:
            raise ValueError(f"Unknown plot type: {plot_type}")

    labels = [
        f"{location}\n(n={counts[location]})"
        for location in means.index
    ]

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_xlim(-0.5, len(labels) - 0.5)

    ax.set_ylabel(ylabel)
    ax.set_xlabel("Location")
    ax.set_title(f"{title}\nMean ± sample standard deviation")
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()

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
    title: str,
    output_dir: Path,
    locations: list[str] | None = None
) -> None:

    fig, ax = plt.subplots(figsize=(10, 6))

    if locations is None:
        locations = sorted(df["location"].unique())

    labels = []

    for i, location in enumerate(locations):

        values = df.loc[df["location"] == location, metric].dropna()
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
    ax.set_xlim(-0.5, len(labels) - 0.5)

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

    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{metric}_individual.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def load_radio_measurements(conn: sqlite3.Connection) -> pd.DataFrame:

    query = """
        SELECT
            l.name AS location,
            l.environment,
            l.city,
            l.country,
            rs.session_id,
            rs.captured_at,
            rs.network_mode,
            rs.operator_name,
            rs.reported_bandwidth,
            rc.*
        FROM RadioCarrier AS rc
        JOIN RadioSnapshot AS rs
            ON rc.snapshot_id = rs.snapshot_id
        JOIN MeasurementSession AS ms
            ON rs.session_id = ms.session_id
        JOIN Location AS l
            ON ms.location_id = l.location_id
        ORDER BY rs.captured_at, rc.carrier_id
    """

    return pd.read_sql_query(query, conn)


def split_radio_measurements(
    df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:

    lte_primary = df[
        (df["technology"] == "LTE") &
        (df["carrier_role"].isin(["primary", "anchor"]))
    ].copy()

    lte_secondary = df[
        (df["technology"] == "LTE") &
        (df["carrier_role"] == "secondary")
    ].copy()

    nr = df[
        df["technology"] == "NR"
    ].copy()

    return lte_primary, lte_secondary, nr


def generate_plots(
    df: pd.DataFrame,
    metrics: dict[str, str],
    category: str,
    locations: list[str] | None = None
) -> None:

    summary = summarize_measurements(
        df, list(metrics.keys())
    )

    output_dir = Path("results/figures") / category

    for metric, ylabel in metrics.items():

        name = ylabel.split(" [")[0]

        plot_type = (
            "errorbar"
            if ylabel.endswith(("[dB]", "[dBm]"))
            else "bar"
        )

        plot_metric(
            summary,
            metric,
            ylabel,
            f"Average {name} by location",
            output_dir,
            plot_type=plot_type,
            locations=locations
        )

        plot_individual_measurements(
            df,
            metric,
            ylabel,
            f"Individual {name} measurements",
            output_dir,
            locations=locations
        )


def summarize_snapshots(df: pd.DataFrame) -> pd.DataFrame:

    records = []

    for snapshot_id, group in df.groupby("snapshot_id"):

        lte = group[group["technology"] == "LTE"]
        nr = group[group["technology"] == "NR"]

        records.append({
            "snapshot_id": snapshot_id,
            "location": group["location"].iloc[0],
            "environment": group["environment"].iloc[0],
            "captured_at": group["captured_at"].iloc[0],

            "lte_carriers": len(lte),
            "nr_carriers": len(nr),
            "total_carriers": len(group),

            "lte_bands": "+".join(sorted(lte["band"].dropna())),
            "nr_bands": "+".join(sorted(nr["band"].dropna())),

            "lte_bandwidth_mhz": lte["bandwidth_mhz"].sum(
                min_count=len(lte)
            ),

            "nr_bandwidth_mhz": nr["bandwidth_mhz"].sum(
                min_count=len(nr)
            ),

            "total_bandwidth_mhz": group["bandwidth_mhz"].sum(
                min_count=len(group)
            )
        })

    return pd.DataFrame(records)