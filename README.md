# Cellular Network Performance

A Python and SQLite project for storing, organizing, and analyzing real-world LTE and 5G cellular network measurements.

The project was initially developed for a mobile communications laboratory assignment, using field measurements collected in Almaty, Kazakhstan. Its longer-term goal is to support comparative studies across different locations, network operators, environments, and countries.

## 1. Project Overview

The project provides a structured SQLite database for managing cellular network measurements, including:

- Download and upload throughput
- Network latency, jitter, and packet loss
- Radio signal strength and quality (RSRP, RSRQ, SINR)
- LTE and NR carrier information
- Network operator and frequency band information
- Measurement location, environment, and timestamp

The current implementation focuses on database design and basic data management. Automated measurement collection, statistical analysis, and visualization are planned extensions.

## 2. Technology Stack

- **Python 3.11** – Application development
- **SQLite** – Relational database management
- **Git** – Version control

The current Python code uses only the standard library. No third-party Python packages are required.

## 3. Database Structure

The database uses five related tables:

| Table | Description |
|---|---|
| `Location` | Measurement locations, geographic information, and indoor/outdoor classification |
| `MeasurementSession` | Measurement sessions associated with locations |
| `Speedtest` | Throughput, latency, jitter, and packet loss measurements |
| `RadioSnapshot` | Network information captured during measurement sessions |
| `RadioCarrier` | Individual LTE/NR carrier parameters associated with radio snapshots |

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

A location can contain multiple measurement sessions. Each session can have multiple speed tests and radio snapshots. Each radio snapshot can contain multiple carrier records.

The schema includes foreign keys, data validation constraints, and indexes for common queries.

## 4. Repository Structure

```text
cellular-network-performance/
├── main.py
├── measurements.db
├── schema.sql
├── migration_v2.sql
├── .gitignore
└── README.md
```

- `main.py` – Basic location initialization and database interaction
- `measurements.db` – SQLite database containing measurement records
- `schema.sql` – Complete database schema (version 2)
- `migration_v2.sql` – Migration script for upgrading an existing version 1 database to version 2

## 5. Installation

### Clone the Repository

```bash
git clone https://github.com/ZoltanHuszti/cellular-network-performance.git
cd cellular-network-performance
```

### Requirements

Python 3.11 is the development version used for this project.

No additional Python dependencies are currently required.

### Run the Application

On Windows:

```powershell
python main.py
```

On Linux:

```bash
python3 main.py
```

Run the program from the repository root directory.

The current script connects to `measurements.db`, creates the `Location` table if necessary, inserts four predefined locations using conflict-safe SQL statements, and prints the stored locations.

The script modifies the local database but does not automatically perform network measurements or generate performance reports.

## 6. Database Initialization

The repository includes an existing SQLite database.

To create a separate, empty database using the current schema, run:

```bash
sqlite3 new_measurements.db ".read schema.sql"
```

This command requires the SQLite command-line utility.

Alternatively, the database can be initialized with Python:

```python
import sqlite3
from pathlib import Path

conn = sqlite3.connect("new_measurements.db")
conn.executescript(Path("schema.sql").read_text(encoding="utf-8"))
conn.close()
```

The current `schema.sql` creates version 2 of the database.

### Database Migration

The `migration_v2.sql` script is intended exclusively for upgrading an existing version 1 database containing the original five-table structure.

Create a backup before running a migration.

Do not run the migration on an already upgraded version 2 database.

## 7. Example SQL Query

The following query retrieves speed test measurements together with their location and session information:

```sql
SELECT
    l.name AS location,
    l.city,
    l.country,
    ms.started_at,
    s.download_mbps,
    s.upload_mbps,
    s.ping_ms
FROM Speedtest AS s
JOIN MeasurementSession AS ms
    ON s.session_id = ms.session_id
JOIN Location AS l
    ON ms.location_id = l.location_id
ORDER BY ms.started_at;
```

The database supports comparisons across locations, measurement sessions, and network environments.

## 8. Data Management

SQLite serves as the primary source of truth for the measurement data.

The database schema is version-controlled through SQL files. The current repository also tracks `measurements.db`.

Database backup files and temporary SQLite files are excluded from Git.

Measurement data should be reviewed for sensitive or identifying information before being published or shared.

## 9. Planned Development

Future development may include:

- Automated data import and validation
- Statistical analysis using pandas
- Data visualization using matplotlib
- Comparisons between indoor and outdoor environments
- LTE and 5G performance comparisons
- Cross-country comparisons between Kazakhstan and Hungary
- More advanced radio signal quality and throughput analysis

## 10. Project Status

**Work in progress.**

The database schema and basic Python database operations are implemented. Measurement processing, analytical workflows, and visualization remain under development.