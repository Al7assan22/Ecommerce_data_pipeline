# E-Commerce Data Engineering Pipeline

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Airflow](https://img.shields.io/badge/Apache%20Airflow-3.2.1-017CEE?logo=apacheairflow&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-2022-CC2927?logo=microsoftsqlserver&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

An end-to-end batch data engineering pipeline that extracts product data from a REST API, processes it through a **Medallion Architecture** (Bronze, Silver, Gold), and orchestrates the whole workflow with **Apache Airflow**.

The project demonstrates practical data extraction, transformation, loading, workflow orchestration, containerization, logging, and data quality validation.

![Airflow DAG graph](docs/images/airflow_dag_graph.png)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Technologies](#technologies)
- [Pipeline Workflow](#pipeline-workflow)
- [Database Design](#database-design)
- [Project Structure](#project-structure)
- [Data Quality](#data-quality)
- [Reliability and Error Handling](#reliability-and-error-handling)
- [Getting Started](#getting-started)
- [Execution Results](#execution-results)
- [Future Improvements](#future-improvements)
- [License](#license)
- [Author](#author)

---

## Project Overview

This project builds an automated ETL pipeline for e-commerce product data using the [DummyJSON Products API](https://dummyjson.com/products).

The pipeline extracts product information, saves it as a CSV file, and loads it into SQL Server. The data is then processed through three layers:

| Layer | Purpose |
| ----- | ------- |
| **Bronze** | Stores raw extracted data exactly as received. |
| **Silver** | Cleans and standardizes product information. |
| **Gold** | Generates aggregated, business-level data for analytics. |

Apache Airflow orchestrates the pipeline and manages task dependencies, execution, retries, and monitoring.

---

## Architecture

```mermaid
flowchart TD
    A[DummyJSON API] --> B[Python Extraction]
    B --> C[(CSV file<br/>data/products.csv)]
    C --> D[(Bronze<br/>bronze.products_raw)]
    D --> E[(Silver<br/>silver.products)]
    E --> F[(Gold<br/>gold.category_summary)]
    F --> G{{Data Quality Checks}}

    subgraph Airflow["Apache Airflow DAG: ecommerce_pipeline"]
        B
        D
        E
        F
        G
    end
```

**Infrastructure**

- Docker Compose runs all services.
- Apache Airflow (API server, scheduler, DAG processor, triggerer) orchestrates execution.
- SQL Server 2022 stores the business data.
- PostgreSQL stores Airflow metadata.

---

## Technologies

| Technology     | Purpose                              |
| -------------- | ------------------------------------ |
| Python         | ETL development and data processing  |
| SQL Server     | Relational data storage              |
| T-SQL          | Data transformation and validation   |
| Apache Airflow | Workflow orchestration               |
| PostgreSQL     | Airflow metadata database            |
| Docker         | Containerization                     |
| Docker Compose | Multi-container management           |
| Pandas         | CSV processing and data manipulation |
| Requests       | REST API communication               |
| PyODBC         | SQL Server connectivity              |
| SQLAlchemy     | Database connectivity and loading    |
| GitHub Actions | Continuous integration               |

---

## Pipeline Workflow

The Airflow DAG is named `ecommerce_pipeline` and consists of five sequential tasks.

### 1. Extract Products

Script: `include/scripts/extract_products.py`

- Connects to the DummyJSON Products API.
- Retrieves product records using pagination.
- Handles API responses and HTTP errors.
- Saves extracted records into `data/products.csv`.
- Logs extraction progress and errors.

### 2. Load Products into Bronze

Script: `include/scripts/load_products.py`

- Reads the extracted CSV file using Pandas.
- Converts nested structures (tags, dimensions, reviews, meta, images) into JSON strings.
- Truncates and reloads `bronze.products_raw`.
- Validates that the loaded row count matches the CSV.

### 3. Bronze to Silver

Script: `include/scripts/bronze_to_silver.py` · SQL: `include/sql/bronze_to_silver.sql`

- Reads raw product records from Bronze.
- Trims whitespace and converts empty strings to `NULL`.
- Filters out records without an ID, name, or price.
- Loads cleaned records into `silver.products` inside a transaction.

### 4. Silver to Gold

Script: `include/scripts/silver_to_gold.py` · SQL: `include/sql/silver_to_gold.sql`

Aggregates products by category and calculates total products, average / minimum / maximum price, total stock, and average rating. Results are stored in `gold.category_summary`.

### 5. Data Quality Checks

Script: `include/scripts/data_quality_checks.py` · SQL: `include/sql/data_quality_checks.sql`

Runs validation rules against Silver and Gold. If any rule fails the task fails and the DAG run is marked as failed (see [Data Quality](#data-quality)).

### Task Dependencies

```text
extract_products >> load_products >> bronze_to_silver >> silver_to_gold >> data_quality_checks
```

---

## Database Design

The project uses a SQL Server database named `ecommerce` with three schemas that follow the Medallion Architecture. The full DDL is in [`include/sql/00_init_database.sql`](include/sql/00_init_database.sql).

| Schema | Table | Description |
| ------ | ----- | ----------- |
| `bronze` | `products_raw` | Raw API data (22 columns, nested fields stored as JSON text). |
| `silver` | `products` | Cleaned product data: `product_id`, `product_name`, `category`, `price`, `discount_percentage`, `rating`, `stock_quantity`, `brand`, `sku`, `availability_status`. |
| `gold` | `category_summary` | Per-category aggregates: `total_products`, `average_price`, `min_price`, `max_price`, `total_stock`, `average_rating`. |

---

## Project Structure

```text
Ecommerce_data_pipeline/
├── .github/workflows/ci.yml      # Lint and compile checks
├── dags/
│   └── ecommerce_pipeline.py     # Airflow DAG definition
├── data/
│   └── products.csv              # Extracted data (generated by the pipeline)
├── docs/images/
│   └── airflow_dag_graph.png     # DAG graph screenshot
├── include/
│   ├── scripts/                  # Python ETL scripts
│   │   ├── extract_products.py
│   │   ├── load_products.py
│   │   ├── bronze_to_silver.py
│   │   ├── silver_to_gold.py
│   │   ├── data_quality_checks.py
│   │   ├── logger_config.py      # Shared logging setup
│   │   ├── test_connection.py    # Helper: verify SQL Server connectivity
│   │   └── validate_products.py  # Helper: inspect the extracted CSV
│   └── sql/                      # T-SQL scripts
│       ├── 00_init_database.sql
│       ├── bronze_to_silver.sql
│       ├── silver_to_gold.sql
│       └── data_quality_checks.sql
├── .env.example                  # Template for environment variables
├── Dockerfile                    # Custom Airflow image
├── docker-compose.yaml           # Full local stack
├── requirements.txt              # Local development dependencies
├── requirements-airflow.txt      # Dependencies installed in the Airflow image
├── LICENSE
└── README.md
```

---

## Data Quality

The final task executes the following checks. Each failure raises a dedicated SQL error that fails the Airflow task.

| # | Check | Error code |
| - | ----- | ---------- |
| 1 | `product_id`, `product_name`, and `price` in Silver are never `NULL`. | 50001 |
| 2 | No duplicate `product_id` values in Silver. | 50002 |
| 3 | No negative prices in Silver. | 50003 |
| 4 | Total products in Gold equals the number of categorized products in Silver. | 50004 |

---

## Reliability and Error Handling

- **Retries:** every task retries up to 3 times with exponential backoff (starting at 1 minute).
- **Transactions:** Silver and Gold transformations run inside transactions with `XACT_ABORT ON` and roll back on any error.
- **Idempotent loads:** each layer is truncated and reloaded, so re-running the DAG never duplicates data.
- **Validation after load:** the Bronze load verifies the row count against the source CSV.
- **API resilience:** requests use a 30-second timeout and `raise_for_status`, with specific handling for timeouts and HTTP errors.
- **Structured logging:** a shared logger sends `INFO`/`WARNING` to stdout and `ERROR`/`CRITICAL` to stderr, with timestamps.
- **Secrets management:** all credentials come from environment variables; nothing sensitive is committed.

---

## Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- Git

### 1. Clone the repository

```bash
git clone https://github.com/Al7assan22/Ecommerce_data_pipeline.git
cd Ecommerce_data_pipeline
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Open `.env` and replace every placeholder password and secret. The SQL Server password must meet SQL Server's complexity rules, and `DB_PASSWORD` must match `MSSQL_SA_PASSWORD`.

### 3. Build and start the stack

```bash
docker compose up -d --build
```

### 4. Create the database objects (first run only)

```bash
docker compose exec sqlserver /opt/mssql-tools18/bin/sqlcmd \
  -S localhost -U sa -P "<your MSSQL_SA_PASSWORD>" -C \
  -i /sql/00_init_database.sql
```

### 5. Run the pipeline

1. Open the Airflow UI at <http://localhost:8080>. If a login is required, the generated admin password is printed in the logs: `docker compose logs airflow-apiserver`.
2. Enable the `ecommerce_pipeline` DAG and trigger it.
3. Watch the five tasks run in the Graph view.

### 6. Query the results

```sql
SELECT * FROM gold.category_summary ORDER BY total_products DESC;
```

### Stopping the stack

```bash
docker compose down        # keep data
docker compose down -v     # remove volumes as well
```

---

## Execution Results

A successful run of the `ecommerce_pipeline` DAG, with all five tasks completing in order:

![Successful DAG run](docs/images/airflow_dag_graph.png)

The pipeline extracts 194 products and produces one summary row per product category in `gold.category_summary`.

---

## Future Improvements

- Add a schedule (daily or hourly) instead of manual triggering.
- Use incremental loading instead of full truncate-and-reload.
- Store database credentials in Airflow Connections or a secrets backend.
- Add unit tests with `pytest` and run them in CI.
- Introduce `dbt` for transformation lineage and documentation.
- Add failure alerting (email or Slack) on task failure.
- Connect the Gold layer to a BI dashboard such as Power BI.

---

## License

This project is licensed under the [MIT License](LICENSE).

---

## Author

**Al7assan22** — [GitHub](https://github.com/Al7assan22)
