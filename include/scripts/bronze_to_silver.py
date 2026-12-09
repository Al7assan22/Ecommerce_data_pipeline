
import os
import pyodbc

from pathlib import Path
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
    raise ValueError("Missing database configuration")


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


# Define SQL file path
project_path = Path(__file__).resolve().parents[2]

sql_file = project_path / "include" / "sql" / "bronze_to_silver.sql"


try:

    logger.info("Starting Bronze to Silver transformation")

    # Read SQL script
    with open(sql_file, "r", encoding="utf-8") as file:
        sql_script = file.read()

    logger.info("SQL script loaded successfully!")


    # Remove SQL Server batch separators
    sql_script = "\n".join(
        line for line in sql_script.splitlines()
        if line.strip().upper() != "GO"
    )


    # Connect to SQL Server
    connection = pyodbc.connect(connection_string)

    logger.info("SQL Server connection successful!")


    # Execute SQL script
    cursor = connection.cursor()

    cursor.execute(sql_script)

    connection.commit()

    logger.info("Bronze to Silver transformation completed successfully!")


except Exception:

    if "connection" in locals():
        connection.rollback()

    logger.exception("Bronze to Silver transformation failed")
    raise


finally:

    if "connection" in locals():
        connection.close()
        logger.info("SQL Server connection closed")
