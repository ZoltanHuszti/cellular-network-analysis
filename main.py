from config import GENERATE_PLOTS, EXPORT_TABLES
from pipeline import run_analysis


def main():
    run_analysis(generate_plots=GENERATE_PLOTS, export_tables=EXPORT_TABLES)


if __name__ == "__main__":
    main()