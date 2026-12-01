# Cellular Network Performance

A Python and SQLite project for storing, processing, analyzing, and visualizing real-world LTE and 5G cellular network measurements.

The project was initially developed for a mobile communications laboratory assignment using field measurements collected in Almaty, Kazakhstan. Its longer-term goal is to support comparative studies across different locations, network operators, environments, and countries.

## 1. Project Overview

The project provides an automated workflow for managing and analyzing cellular network measurements.

### Implemented Features

- Structured SQLite measurement database
- Validated JSON data import
- Descriptive statistical analysis
- Indoor and outdoor environment comparisons
- Location-weighted performance analysis
- LTE and NR radio parameter analysis
- Carrier aggregation and bandwidth analysis
- Pearson and Spearman correlation analysis
- Leave-one-out sensitivity analysis
- Automated diagram generation
- Automated Excel export
- Automated data importer tests

SQLite serves as the primary source of truth. All analytical results, diagrams, and Excel workbooks are generated from the stored measurement data.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Application development |
| SQLite | Relational database management |
| pandas | Data processing and statistical analysis |
| NumPy | Numerical calculations |
| SciPy | Statistical calculations |
| Matplotlib | Data visualization |
| adjustText | Automatic diagram label positioning |
| openpyxl | Excel export |
| pytest | Automated testing |
| Git | Version control |

## 3. Measurement Dataset

The current dataset contains field measurements collected at five locations in Almaty, Kazakhstan.

| Location | Environment |
|---|---|
| Baykonur | Indoor |
| Satbayev hall | Indoor |
| Republic Square | Outdoor |
| Tolebayev | Indoor |
| Terenkur | Outdoor |

### Dataset Summary

| Record type | Count |
|---|---:|
| Measurement locations | 5 |
| Measurement sessions | 5 |
| Speed tests | 18 |
| Radio snapshots | 16 |
| Radio carrier records | 45 |

### Recorded Parameters

Network performance:

- Download and upload throughput
- Idle and loaded latency
- Jitter
- Packet loss

Radio network parameters:

- Reference Signal Received Power (RSRP)
- Reference Signal Received Quality (RSRQ)
- Received Signal Strength Indicator (RSSI)
- Signal-to-Noise Ratio (SNR)
- Signal-to-Interference-plus-Noise Ratio (SINR), where available
- Channel Quality Indicator (CQI)
- Timing advance
- LTE and NR frequency bands
- Carrier bandwidth
- Physical Cell Identity (PCI)
- Primary and secondary carrier information

Missing or unavailable measurements are stored as NULL values rather than estimated or replaced with zeros.

## 4. Database Structure

The database uses five related tables.

| Table | Description |
|---|---|
| `Location` | Measurement locations and geographic information |
| `MeasurementSession` | Measurement sessions associated with locations |
| `Speedtest` | Throughput, latency, jitter, and packet loss measurements |
| `RadioSnapshot` | Network information captured during measurement sessions |
| `RadioCarrier` | Individual LTE and NR carrier parameters |

### Table Relationships

```text
Location
   |
   +── MeasurementSession
              |
              +── Speedtest
              |
              +── RadioSnapshot
                        |
                        +── RadioCarrier
```

A location can contain multiple measurement sessions. Each session can contain multiple speed tests and radio snapshots. Each radio snapshot can contain multiple carrier records.

The schema includes foreign keys, validation constraints, and indexes for common queries.

The current database schema version is 2.

## 5. Software Architecture

The application uses a modular architecture that separates database operations, statistical analysis, visualization, and export functionality.

```mermaid
flowchart TD
    A[main.py] --> B[pipeline.py]
    C[config.py] -. Configuration .-> B
    D[(SQLite Database)] --> E[Data Loading]
    B --> E
    E --> F[Statistical Analysis]
    F --> G[Diagram Generation]
    F --> H[Excel Export]
    G --> I[PNG Figures]
    H --> J[XLSX Workbooks]
```

### Repository Structure

```text
cellular-network-performance/
├── main.py
├── config.py
├── pipeline.py
├── database.py
├── importer.py
├── analysis.py
├── plotting.py
├── exporter.py
├── test_importer.py
├── measurements.db
├── schema.sql
├── migration_v2.sql
├── requirements.txt
├── requirements-dev.txt
├── data/
├── results/
├── .gitignore
└── README.md
```

| Module | Responsibility |
|---|---|
| `main.py` | Application entry point |
| `config.py` | Execution settings, metric definitions, and output paths |
| `pipeline.py` | Measurement processing workflow |
| `database.py` | Database connections and database operations |
| `importer.py` | Measurement import and validation |
| `analysis.py` | Data loading, processing, and statistical calculations |
| `plotting.py` | Automated diagram generation |
| `exporter.py` | Excel workbook generation |
| `test_importer.py` | Automated importer tests |

The `results/` directory is generated automatically and excluded from version control.

## 6. Installation

### Clone the Repository

```bash
git clone https://github.com/ZoltanHuszti/cellular-network-performance.git
cd cellular-network-performance
```

### Create a Virtual Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

For development and testing:

```bash
python -m pip install -r requirements-dev.txt
```

Python 3.11.1 was used in the tested development environment.

## 7. Running the Application

Configure the required outputs in `config.py`:

```python
GENERATE_PLOTS = True
EXPORT_TABLES = True
```

Run the application:

```bash
python main.py
```

The application loads measurements from the SQLite database, performs statistical calculations, and generates the selected outputs.

The analysis workflow does not modify the stored measurement records.

Output directories are created automatically.

## 8. Statistical Analysis

### Descriptive Statistics

The application calculates the following statistics for selected measurement parameters:

- Number of valid observations
- Arithmetic mean
- Median
- Sample standard deviation
- Minimum
- Maximum

Both individual measurements and aggregated results are visualized.

### Environment-Based Analysis

Measurements are grouped into indoor and outdoor environments.

Two aggregation approaches are used for network performance analysis:

- **Measurement-weighted analysis:** Each individual measurement contributes equally.
- **Location-weighted analysis:** Each location contributes equally through its mean values.

The second approach reduces the influence of unequal measurement counts across locations.

### Radio Network Analysis

Radio measurements are separated into:

- Primary LTE carriers
- Secondary LTE carriers
- NR carriers

Carrier aggregation analysis evaluates the number of recorded carriers and their reported bandwidth.

### Correlation Analysis

Pearson and Spearman correlation coefficients are calculated between selected network performance and radio parameters.

Since speed tests and radio snapshots were not always recorded simultaneously, the correlation analysis uses location-level averages instead of directly pairing individual measurements.

The number of valid observations is recorded for each correlation coefficient.

### Sensitivity Analysis

Leave-one-out sensitivity analysis evaluates the stability of selected correlations by excluding one location at a time and recalculating the correlation coefficients.

This method helps identify correlations that are strongly influenced by individual measurement locations.

## 9. Generated Results

For the current dataset, a complete application run generates 148 PNG diagrams and four Excel workbooks.

### Diagrams

| Analysis category | Number of diagrams |
|---|---:|
| Location-based analysis | 58 |
| Environment-based analysis | 58 |
| Location-weighted analysis | 14 |
| Correlation matrices | 2 |
| Correlation scatter plots | 12 |
| Sensitivity analysis | 4 |
| **Total** | **148** |

### Excel Workbooks

| File | Content |
|---|---|
| `raw_measurements.xlsx` | Measurement records and carrier aggregation data |
| `descriptive_statistics.xlsx` | Location-based descriptive statistics |
| `environment_analysis.xlsx` | Indoor/outdoor and location-weighted statistics |
| `correlation_analysis.xlsx` | Correlation matrices, observation counts, and sensitivity results |

The four workbooks contain a total of 25 worksheets for the current dataset.

### Output Structure

```text
results/
├── figures/
│   ├── speedtest/
│   ├── lte_primary/
│   ├── lte_secondary/
│   ├── nr/
│   ├── carrier_aggregation/
│   ├── environment/
│   └── correlation/
└── tables/
    ├── raw_measurements.xlsx
    ├── descriptive_statistics.xlsx
    ├── environment_analysis.xlsx
    └── correlation_analysis.xlsx
```

## 10. Database Initialization and Migration

The repository includes an existing SQLite database containing the collected measurements.

To create a separate, empty database using the current schema:

```bash
sqlite3 new_measurements.db ".read schema.sql"
```

Alternatively, the database can be initialized using Python:

```python
import sqlite3
from pathlib import Path

conn = sqlite3.connect("new_measurements.db")

try:
    conn.executescript(
        Path("schema.sql").read_text(encoding="utf-8")
    )
finally:
    conn.close()
```

### Database Migration

The `migration_v2.sql` script is intended exclusively for upgrading an existing version 1 database to version 2.

Create a backup before running a migration.

Do not run the migration on an already upgraded version 2 database.

## 11. Example SQL Query

The following query retrieves speed test measurements together with their location and session information:

```sql
SELECT
    l.name AS location,
    l.city,
    l.country,
    ms.started_at,
    s.measured_at,
    s.download_mbps,
    s.upload_mbps,
    s.ping_ms
FROM Speedtest AS s
JOIN MeasurementSession AS ms
    ON s.session_id = ms.session_id
JOIN Location AS l
    ON ms.location_id = l.location_id
ORDER BY s.measured_at;
```

## 12. Testing

Install the development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Check dependency compatibility:

```bash
python -m pip check
```

Run the automated tests:

```bash
python -m pytest -v
```

The current test suite covers:

- Measurement session import
- Invalid timestamp rejection
- Protected database column validation
- Transaction rollback after failed imports

Current test status: **4 passed**.

The complete analysis workflow has also been tested by regenerating all output diagrams and Excel workbooks.

## 13. Data Management

SQLite is the single source of truth for measurement data.

Excel workbooks are supplementary outputs intended for inspection, reporting, and data sharing.

The database schema is version-controlled through SQL files. The current repository also tracks `measurements.db`.

Generated results, virtual environments, database backups, temporary SQLite files, and Python cache files are excluded from Git.

Measurement data should be reviewed for sensitive or identifying information before publication or sharing.

## 14. Limitations

The current dataset is relatively small and contains measurements from only five locations.

The following limitations should be considered when interpreting the results:

- Unequal measurement counts across locations
- Limited number of independent measurement locations
- Non-simultaneous speed tests and radio snapshots
- Missing or unavailable radio parameters
- Differences in network load and speed test servers
- Limited information about active carrier allocation
- Potential influence of individual locations on correlation coefficients

Reported carrier bandwidth does not necessarily represent the bandwidth actively allocated to the measurement device.

Correlation results are exploratory and should not be interpreted as evidence of causal relationships.

## 15. Future Development

Potential future extensions include:

- Automated measurement collection
- Larger and more balanced measurement datasets
- Time-synchronized network and radio measurements
- Comparisons between different network operators
- More detailed LTE and 5G performance comparisons
- Cross-country comparisons between Kazakhstan and Hungary
- Extended statistical and automated regression testing

## 16. Project Status

**Core implementation completed.**

Database management, validated data import, statistical analysis, automated visualization, and Excel export are implemented and operational.

The project remains open to future measurement campaigns and analytical extensions.