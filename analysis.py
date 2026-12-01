import sqlite3
import pandas as pd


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
