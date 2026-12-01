import sqlite3
import numpy as np
import pandas as pd
from pathlib import Path
from adjustText import adjust_text
import matplotlib.pyplot as plt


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


def plot_metric(
    summary: pd.DataFrame,
    metric: str,
    ylabel: str,
    title: str,
    output_dir: Path,
    plot_type: str = "bar",
    groups: list[str] | None = None,
    xlabel: str = "Location"
) -> None:

    if groups is not None:
        summary = summary.reindex(groups)

    means = summary[metric]["mean"]
    stds = summary[metric]["std"]
    counts = summary[metric]["count"].fillna(0).astype(int)

    fig, ax = plt.subplots(figsize=(10, 6))

    for i, group in enumerate(means.index):

        if counts[group] == 0:
            ax.text(
                i, 0.03, "No data",
                transform=ax.get_xaxis_transform(),
                ha="center"
            )
            continue

        error = stds[group] if counts[group] > 1 else None

        if plot_type == "errorbar":
            ax.errorbar(
                i,
                means[group],
                yerr=error,
                fmt="o",
                capsize=5,
                color="tab:blue"
            )

        elif plot_type == "bar":
            ax.bar(
                i,
                means[group],
                yerr=error,
                capsize=5,
                color="tab:blue"
            )

            if means[group] == 0:
                ax.plot(i, 0, "o", color="tab:blue")

        else:
            raise ValueError(f"Unknown plot type: {plot_type}")

    labels = [
        f"{group}\n(n={counts[group]})"
        for group in means.index
    ]

    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_xlim(-0.5, len(labels) - 0.5)

    ax.set_ylabel(ylabel)
    ax.set_xlabel(xlabel)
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
    groups: list[str] | None = None,
    group_by: str = "location",
    xlabel: str = "Location",
    point_label: str = "Individual measurement",
    mean_label: str = "Mean"
) -> None:

    fig, ax = plt.subplots(figsize=(10, 6))

    if groups is None:
        groups = sorted(df[group_by].dropna().unique())

    labels = []

    for i, group in enumerate(groups):

        values = df.loc[df[group_by] == group, metric].dropna()
        count = len(values)

        labels.append(f"{group}\n(n={count})")

        if count == 0:
            ax.text(
                i, 0.03, "No data",
                transform=ax.get_xaxis_transform(),
                ha="center"
            )
            continue

        # Individual measurements
        spacing = min(0.06, 0.6 / max(count - 1, 1))

        positions = [
            i + (j - (count - 1) / 2) * spacing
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

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(axis="y", alpha=0.3)

    ax.scatter([], [], color="tab:blue",
               label=point_label)

    ax.plot([], [], color="tab:red",
            label=mean_label)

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
    groups: list[str] | None = None,
    group_by: str = "location",
    xlabel: str = "Location",
    point_label: str = "Individual measurement",
    mean_label: str = "Mean",
    location_weighted: bool = False
) -> None:

    summary = summarize_measurements(
        df,
        list(metrics.keys()),
        group_by=group_by
    )

    output_dir = Path("results/figures") / category

    for metric, ylabel in metrics.items():

        name = ylabel.split(" [")[0]

        if location_weighted:
            average_title = f"Mean of location averages: {name}"
            individual_title = f"{name} by location means"
        else:
            average_title = f"Average {name} by {xlabel.lower()}"
            individual_title = f"Individual {name} measurements"

        plot_type = (
            "errorbar"
            if ylabel.endswith(("[dB]", "[dBm]"))
            else "bar"
        )

        plot_metric(
            summary,
            metric,
            ylabel,
            average_title,
            output_dir,
            plot_type=plot_type,
            groups=groups,
            xlabel=xlabel
        )

        plot_individual_measurements(
            df,
            metric,
            ylabel,
            individual_title,
            output_dir,
            groups=groups,
            group_by=group_by,
            xlabel=xlabel,
            point_label=point_label,
            mean_label=mean_label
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


def calculate_location_means(df: pd.DataFrame, metrics: list[str]) -> pd.DataFrame:

    return df.groupby(
        ["environment", "location"],
        as_index=False
    )[metrics].mean()


def prepare_correlation_data(
    speedtests: pd.DataFrame,
    lte_primary: pd.DataFrame,
    nr: pd.DataFrame,
    snapshots: pd.DataFrame
) -> pd.DataFrame:

    speedtest_metrics = [
        "download_mbps",
        "upload_mbps",
        "ping_ms",
        "jitter_ms",
        "download_latency_ms",
        "upload_latency_ms",
        "packet_loss_pct"
    ]

    lte_metrics = [
        "rsrp_dbm",
        "rsrq_db",
        "rssi_dbm",
        "snr_db",
        "cqi",
        "ta_distance_m"
    ]

    nr_metrics = [
        "ss_rsrp_dbm",
        "ss_rsrq_db",
        "ss_snr_db"
    ]

    snapshot_metrics = [
        "lte_carriers",
        "nr_carriers",
        "total_carriers",
        "lte_bandwidth_mhz",
        "nr_bandwidth_mhz",
        "total_bandwidth_mhz"
    ]

    speedtest_means = calculate_location_means(
        speedtests, speedtest_metrics
    )

    lte_means = calculate_location_means(
        lte_primary, lte_metrics
    )

    nr_means = calculate_location_means(
        nr, nr_metrics
    )

    snapshot_means = calculate_location_means(
        snapshots, snapshot_metrics
    )

    result = speedtest_means.merge(
        lte_means,
        on=["location", "environment"],
        how="left",
        validate="one_to_one"
    )

    result = result.merge(
        nr_means,
        on=["location", "environment"],
        how="left",
        validate="one_to_one"
    )

    result = result.merge(
        snapshot_means,
        on=["location", "environment"],
        how="left",
        validate="one_to_one"
    )

    return result


def calculate_correlations(
    df: pd.DataFrame,
    method: str = "pearson"
) -> tuple[pd.DataFrame, pd.DataFrame]:

    numeric_df = df.select_dtypes(include="number")

    correlation = numeric_df.corr(
        method=method,
        min_periods=3
    )

    valid = numeric_df.notna().astype(int)
    counts = valid.T @ valid

    return correlation, counts


def plot_correlation_matrix(
    correlation: pd.DataFrame,
    counts: pd.DataFrame,
    method: str,
    output_dir: Path
) -> None:

    fig, ax = plt.subplots(figsize=(18, 16))

    image = ax.imshow(
        correlation,
        cmap="RdBu_r",
        vmin=-1,
        vmax=1
    )

    labels = correlation.columns

    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))

    ax.set_xticklabels(labels, rotation=90)
    ax.set_yticklabels(labels)

    for i in range(len(labels)):
        for j in range(len(labels)):

            value = correlation.iloc[i, j]
            n = counts.iloc[i, j]

            if pd.isna(value):
                continue

            ax.text(
                j, i,
                f"{value:.2f}\n(n={n})",
                ha="center",
                va="center",
                fontsize=7,
                color="white" if abs(value) > 0.6 else "black"
            )

    fig.colorbar(
        image,
        ax=ax,
        label="Correlation coefficient"
    )

    ax.set_title(
        f"{method.capitalize()} correlation matrix"
    )

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{method}_correlation.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def plot_correlation_scatter(
    df: pd.DataFrame,
    x_metric: str,
    y_metric: str,
    xlabel: str,
    ylabel: str,
    output_dir: Path
) -> None:

    data = df[
        ["location", "environment", x_metric, y_metric]
    ].dropna(subset=[x_metric, y_metric])

    n = len(data)

    if n < 3:
        return

    x = data[x_metric]
    y = data[y_metric]

    pearson = x.corr(y, method="pearson")
    spearman = x.corr(y, method="spearman")

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = {
        "Indoor": "tab:blue",
        "Outdoor": "tab:orange"
    }

    for environment, group in data.groupby("environment"):

        ax.scatter(
            group[x_metric],
            group[y_metric],
            color=colors.get(environment, "gray"),
            s=70,
            label=environment,
            zorder=3
        )

    # Location labels
    texts = []

    for _, row in data.iterrows():

        texts.append(
            ax.text(
                row[x_metric],
                row[y_metric],
                row["location"],
                fontsize=9
            )
        )

    # Linear trendline
    if x.nunique() > 1:

        slope, intercept = np.polyfit(x, y, 1)

        x_line = np.linspace(x.min(), x.max(), 100)
        y_line = slope * x_line + intercept

        ax.plot(
            x_line,
            y_line,
            linestyle="--",
            color="gray",
            label="Linear trend"
        )

    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)

    ax.set_title(
        f"{ylabel} vs. {xlabel}\n"
        f"Pearson = {pearson:.3f} | "
        f"Spearman = {spearman:.3f} | n = {n}"
    )

    ax.grid(alpha=0.3)
    ax.legend()
    ax.margins(x=0.15, y=0.15)

    fig.tight_layout()

    adjust_text(
        texts,
        x=x.to_numpy(),
        y=y.to_numpy(),
        ax=ax,
        expand=(1.5, 1.8),
        force_text=(0.5, 0.8),
        force_static=(0.5, 0.8),
        min_arrow_len=3,
        arrowprops=dict(
            arrowstyle="-",
            color="gray",
            lw=0.5
        )
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{y_metric}_vs_{x_metric}.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def calculate_correlation_sensitivity(
    df: pd.DataFrame,
    pairs: list[tuple[str, str]]
) -> pd.DataFrame:

    records = []

    for x_metric, y_metric in pairs:

        data = df[
            ["location", x_metric, y_metric]
        ].dropna(subset=[x_metric, y_metric])

        if len(data) < 3:
            continue

        full_pearson = data[x_metric].corr(
            data[y_metric], method="pearson"
        )

        full_spearman = data[x_metric].corr(
            data[y_metric], method="spearman"
        )

        for location in data["location"].unique():

            subset = data[data["location"] != location]

            if len(subset) < 3:
                continue

            pearson = subset[x_metric].corr(
                subset[y_metric], method="pearson"
            )

            spearman = subset[x_metric].corr(
                subset[y_metric], method="spearman"
            )

            records.append({
                "x_metric": x_metric,
                "y_metric": y_metric,
                "excluded_location": location,
                "n": len(subset),

                "full_pearson": full_pearson,
                "pearson": pearson,
                "pearson_change": pearson - full_pearson,

                "full_spearman": full_spearman,
                "spearman": spearman,
                "spearman_change": spearman - full_spearman
            })

    return pd.DataFrame(records)


def plot_sensitivity_heatmap(
    df: pd.DataFrame,
    method: str,
    metric_labels: dict[str, str],
    output_dir: Path
) -> None:

    data = df.copy()

    data["pair"] = data.apply(
        lambda row: (
            f"{metric_labels[row['x_metric']]} vs. "
            f"{metric_labels[row['y_metric']]}"
        ),
        axis=1
    )

    matrix = data.pivot(
        index="pair",
        columns="excluded_location",
        values=f"{method}_change"
    )

    matrix = matrix.reindex(
        index=data["pair"].unique(),
        columns=data["excluded_location"].unique()
    )

    fig, ax = plt.subplots(figsize=(13, 9))

    cmap = plt.get_cmap("RdBu_r").copy()
    cmap.set_bad("lightgray")

    image = ax.imshow(
        matrix.to_numpy(),
        cmap=cmap,
        vmin=-1,
        vmax=1,
        aspect="auto"
    )

    ax.set_xticks(range(len(matrix.columns)))
    ax.set_yticks(range(len(matrix.index)))

    ax.set_xticklabels(
        matrix.columns,
        rotation=30,
        ha="right"
    )

    ax.set_yticklabels(matrix.index)

    for i in range(len(matrix.index)):
        for j in range(len(matrix.columns)):

            value = matrix.iloc[i, j]

            if pd.isna(value):
                label = "N/A"
                color = "black"
            else:
                label = f"{value:+.3f}"
                color = (
                    "white"
                    if abs(value) > 0.6
                    else "black"
                )

            ax.text(
                j, i,
                label,
                ha="center",
                va="center",
                color=color,
                fontsize=9
            )

    fig.colorbar(
        image,
        ax=ax,
        label="Change in correlation coefficient"
    )

    ax.set_xlabel("Excluded location")
    ax.set_ylabel("Variable pair")

    ax.set_title(
        f"{method.capitalize()} correlation sensitivity\n"
        "Leave-one-out analysis"
    )

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{method}_sensitivity.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def plot_correlation_stability(
    df: pd.DataFrame,
    method: str,
    metric_labels: dict[str, str],
    output_dir: Path
) -> None:

    summary = df.groupby(
        ["x_metric", "y_metric"],
        sort=False
    ).agg(
        full=(f"full_{method}", "first"),
        minimum=(method, "min"),
        maximum=(method, "max")
    ).reset_index()

    labels = [
        f"{metric_labels[x]} vs. {metric_labels[y]}"
        for x, y in zip(
            summary["x_metric"],
            summary["y_metric"]
        )
    ]

    fig, ax = plt.subplots(figsize=(13, 8))

    positions = range(len(summary))

    ax.hlines(
        positions,
        summary["minimum"],
        summary["maximum"],
        color="gray",
        linewidth=2,
        label="Leave-one-out range"
    )

    ax.scatter(
        summary["minimum"],
        positions,
        marker="|",
        color="gray",
        s=100
    )

    ax.scatter(
        summary["maximum"],
        positions,
        marker="|",
        color="gray",
        s=100
    )

    ax.scatter(
        summary["full"],
        positions,
        color="tab:blue",
        s=60,
        zorder=3,
        label="Full dataset"
    )

    ax.axvline(
        0,
        color="black",
        linestyle="--",
        alpha=0.5
    )

    ax.set_yticks(list(positions))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()

    ax.set_xlim(-1.05, 1.05)
    ax.set_xlabel("Correlation coefficient")

    ax.set_title(
        f"{method.capitalize()} correlation stability\n"
        "Leave-one-out minimum and maximum"
    )

    ax.grid(axis="x", alpha=0.3)
    ax.legend()

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    fig.savefig(
        output_dir / f"{method}_stability.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close(fig)


def summarize_correlation_stability(
    df: pd.DataFrame,
    method: str
) -> pd.DataFrame:

    summary = df.groupby(
        ["x_metric", "y_metric"],
        sort=False
    ).agg(
        full=(f"full_{method}", "first"),
        minimum=(method, "min"),
        maximum=(method, "max"),
        mean=(method, "mean"),
        std=(method, "std"),
        valid_iterations=(method, "count")
    )

    summary["range"] = (
        summary["maximum"] - summary["minimum"]
    )

    return summary