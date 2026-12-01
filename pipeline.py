from contextlib import closing

import analysis
import config
import exporter
from database import get_connection


def load_measurements():
    with closing(get_connection()) as conn:
        speedtests = analysis.load_speedtests(conn)
        radio = analysis.load_radio_measurements(conn)
        locations = [row['name'] for row in conn.execute(
            'SELECT name FROM Location ORDER BY name'
        )]
    primary, secondary, nr = analysis.split_radio_measurements(radio)
    snapshots = analysis.summarize_snapshots(radio)
    return locations, radio, {
        'Speedtest': (speedtests, config.SPEEDTEST_METRICS, 'speedtest'),
        'LTE primary': (primary, config.LTE_PRIMARY_METRICS, 'lte_primary'),
        'LTE secondary': (secondary, config.LTE_SECONDARY_METRICS, 'lte_secondary'),
        'NR': (nr, config.NR_METRICS, 'nr'),
        'Carrier aggregation': (snapshots, config.SNAPSHOT_METRICS, 'carrier_aggregation'),
    }


def calculate_results(datasets):
    speedtests = datasets['Speedtest'][0]
    location_means = analysis.calculate_location_means(
        speedtests, list(config.SPEEDTEST_METRICS)
    )
    correlation = analysis.prepare_correlation_data(
        speedtests, datasets['LTE primary'][0], datasets['NR'][0],
        datasets['Carrier aggregation'][0]
    )
    pearson, counts = analysis.calculate_correlations(correlation, method='pearson')
    spearman, _ = analysis.calculate_correlations(correlation, method='spearman')
    sensitivity = analysis.calculate_correlation_sensitivity(
        correlation, config.CORRELATION_PAIRS
    )
    return location_means, correlation, pearson, spearman, counts, sensitivity


def generate_figures(locations, datasets, results):
    import plotting

    location_means, correlation, pearson, spearman, counts, sensitivity = results
    for dataset, metrics, category in datasets.values():
        plotting.generate_plots(dataset, metrics, category, locations)
        plotting.generate_plots(
            dataset, metrics, f'environment/{category}',
            groups=config.ENVIRONMENTS, group_by='environment', xlabel='Environment'
        )
    plotting.generate_plots(
        location_means, config.SPEEDTEST_METRICS,
        'environment/location_weighted/speedtest', groups=config.ENVIRONMENTS,
        group_by='environment', xlabel='Environment', point_label='Location mean',
        mean_label='Mean of location means', location_weighted=True
    )
    output_dir = config.FIGURES_DIR / 'correlation'
    for method, matrix in [('pearson', pearson), ('spearman', spearman)]:
        plotting.plot_correlation_matrix(matrix, counts, method, output_dir)
        plotting.plot_sensitivity_heatmap(
            sensitivity, method, config.METRIC_LABELS, output_dir / 'sensitivity'
        )
        plotting.plot_correlation_stability(
            sensitivity, method, config.METRIC_LABELS, output_dir / 'sensitivity'
        )
    for x, y in config.CORRELATION_PAIRS:
        plotting.plot_correlation_scatter(
            correlation, x, y, config.METRIC_LABELS[x], config.METRIC_LABELS[y],
            output_dir / 'scatter'
        )


def export_results(radio, datasets, results):
    location_means, correlation, pearson, spearman, counts, sensitivity = results
    output_dir = config.TABLES_DIR
    exporter.export_workbook({
        'Speedtest': datasets['Speedtest'][0],
        'Radio carriers': radio,
        'LTE primary': datasets['LTE primary'][0],
        'LTE secondary': datasets['LTE secondary'][0],
        'NR': datasets['NR'][0],
        'Snapshot aggregation': datasets['Carrier aggregation'][0],
    }, output_dir / 'raw_measurements.xlsx')

    statistics = {}
    environment = {}
    for name, (dataset, metrics, _) in datasets.items():
        statistics[name] = analysis.summarize_measurements(dataset, list(metrics))
        environment[f'{name} measured'] = analysis.summarize_measurements(
            dataset, list(metrics), group_by='environment'
        )
        if name == 'Speedtest':
            environment['Speedtest location means'] = location_means.set_index('location')
            environment['Speedtest weighted'] = analysis.summarize_measurements(
                location_means, list(metrics), group_by='environment'
            )
    exporter.export_workbook(statistics, output_dir / 'descriptive_statistics.xlsx', include_index=True)
    exporter.export_workbook(environment, output_dir / 'environment_analysis.xlsx', include_index=True)

    correlation_sheets = {
        'Location means': correlation.set_index('location'),
        'Pearson': pearson,
        'Spearman': spearman,
        'Valid observation counts': counts,
        'Sensitivity': sensitivity.set_index(['x_metric', 'y_metric', 'excluded_location']),
    }
    for method in ['pearson', 'spearman']:
        correlation_sheets[f'{method.capitalize()} stability'] = (
            analysis.summarize_correlation_stability(sensitivity, method)
        )
    exporter.export_workbook(correlation_sheets, output_dir / 'correlation_analysis.xlsx', include_index=True)


def run_analysis(*, generate_plots: bool, export_tables: bool):
    if not (generate_plots or export_tables):
        return
    locations, radio, datasets = load_measurements()
    results = calculate_results(datasets)
    if generate_plots:
        generate_figures(locations, datasets, results)
    if export_tables:
        export_results(radio, datasets, results)
