
import os
import json
import pandas as pd

from pathlib import Path
from sqlalchemy import create_engine
from urllib.parse import quote_plus
from dotenv import load_dotenv
from logger_config import get_logger


# Create logger
logger = get_logger(__name__)


# Load environment variables
load_dotenv()


# Read database configuration
server = os.getenv("DB_SERVER")
database = os.getenv("DB_NAME")
username = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
driver = os.getenv("DB_DRIVER")


# Validate database configuration
if not all([server, database, username, password, driver]):
    raise ValueError("Missing database configuration in .env file")


# Build SQL Server connection string
connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)


# Create SQLAlchemy engine
connection_url = (
    "mssql+pyodbc:///?odbc_connect="
    + quote_plus(connection_string)
)

engine = create_engine(connection_url)


# Define CSV file path
project_path = Path(__file__).resolve().parents[2]
csv_file = project_path / "data" / "products.csv"


try:

    logger.info("Starting products loading process")

    # Read CSV file
    df = pd.read_csv(csv_file)

    logger.info("CSV file loaded successfully!")
    logger.info("Number of products: %s", len(df))


    # Convert nested columns to JSON strings
    nested_columns = [
        "tags",
        "dimensions",
        "reviews",
        "meta",
        "images"
    ]

    for column in nested_columns:
        if column in df.columns:
            df[column] = df[column].apply(
                lambda value: (
                    json.dumps(value, ensure_ascii=False)
                    if isinstance(value, (list, dict))
                    else None if pd.isna(value)
                    else value
                )
            )

    logger.info("Nested columns converted to JSON strings")


    # Clear previous data
    with engine.begin() as connection:
        connection.exec_driver_sql(
            "TRUNCATE TABLE bronze.products_raw"
        )

    logger.info("Previous data cleared successfully!")


    # Load data into SQL Server
    df.to_sql(
        name="products_raw",
        schema="bronze",
        con=engine,
        if_exists="append",
        index=False,
        chunksize=100
    )

    logger.info("Products loaded successfully!")


    # Validate loaded rows
    with engine.connect() as connection:

        result = connection.exec_driver_sql(
            "SELECT COUNT(*) FROM bronze.products_raw"
        )

        total_rows = result.scalar()

        logger.info("Total rows in SQL Server: %s", total_rows)

        if total_rows == len(df):
            logger.info("Data validation successful!")

        else:
            raise ValueError(
                f"Data validation failed! Expected {len(df)} rows, got {total_rows}"
            )


except Exception:

    logger.exception("Products loading failed")
    raise


finally:

    engine.dispose()

    logger.info("Database engine disposed")
