
import requests
import pandas as pd

from pathlib import Path
from logger_config import get_logger


# Create logger
logger = get_logger(__name__)


# API configuration
url = "https://dummyjson.com/products"

limit = 30
skip = 0

all_products = []


try:

    logger.info("Starting product extraction")

    # Extract products using pagination
    while True:

        response = requests.get(
            url,
            params={
                "limit": limit,
                "skip": skip
            },
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        products = data["products"]

        all_products.extend(products)

        logger.info(
            "Extracted %s products. Total extracted: %s",
            len(products),
            len(all_products)
        )

        skip += limit

        if skip >= data["total"]:
            break


    # Convert extracted data into DataFrame
    df = pd.DataFrame(all_products)

    logger.info(
        "Total products extracted: %s",
        len(df)
    )


    # Define output CSV path
    project_path = Path(__file__).resolve().parents[2]

    output_file = project_path / "data" / "products.csv"

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    # Save products to CSV
    df.to_csv(
        output_file,
        index=False
    )

    logger.info("Products saved to CSV successfully!")
    logger.info("Output file: %s", output_file)


except requests.exceptions.Timeout:

    logger.exception("API request timed out")
    raise


except requests.exceptions.HTTPError:

    logger.exception("API returned an HTTP error")
    raise


except requests.exceptions.RequestException:

    logger.exception("API request failed")
    raise


except (KeyError, ValueError):

    logger.exception("Invalid API response")
    raise
