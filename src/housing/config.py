
import os
from pathlib import Path

from dotenv import load_dotenv

# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"

BRONZE_DATA_DIR = DATA_DIR / "bronze"
SILVER_DATA_DIR = DATA_DIR / "silver"
GOLD_DATA_DIR = DATA_DIR / "gold"

HOUSING_MARKET_GOLD_PATH = (
    GOLD_DATA_DIR / "housing_market" / "housing_market.parquet"
)

RENTAL_AFFORDABILITY_GOLD_PATH = (
    GOLD_DATA_DIR / "rental_affordability" / "rental_affordability.parquet"
)

# Load environment variables
load_dotenv(PROJECT_ROOT / ".env")


# Database configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "uk_housing_intelligence")
DB_USER = os.getenv("DB_USER", "housing_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")





