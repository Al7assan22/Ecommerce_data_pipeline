
import os
import pyodbc
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Read database configuration
server = os.getenv("DB_SERVER")
database = os.getenv("DB_NAME")
username = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
driver = os.getenv("DB_DRIVER")

# Create connection string
connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)

# Connect to SQL Server
try:
    connection = pyodbc.connect(connection_string)

    print("SQL Server connection successful!")

    connection.close()

except pyodbc.Error as error:
    print("Database connection failed:")
    print(error)
