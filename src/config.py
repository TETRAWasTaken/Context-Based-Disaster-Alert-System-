import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Project Root ---
PROJECT_ROOT = Path(__file__).resolve().parents[1] # Assumes config.py is in src/

# --- Data Paths ---
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
INTERIM_DATA_DIR = DATA_DIR / "interim"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
FACTORS_DIR = PROCESSED_DATA_DIR / "factors"
INVENTORY_DIR = RAW_DATA_DIR / "inventory"
BOUNDARIES_DIR = RAW_DATA_DIR / "boundaries"
DEM_DIR = RAW_DATA_DIR / "dem"
GEOLOGY_DIR = RAW_DATA_DIR / "geology"

# --- Azure Credentials (Loaded from .env) ---
AZURE_DB_URL = os.getenv("AZURE_POSTGRESQL_URL")
AZURE_STORAGE_CONN_STR = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
AZURE_BLOB_CONTAINER_NAME = "geospatial-context"

# --- Project Settings ---
TARGET_CRS = "EPSG:32644" # UTM Zone 44N for Chamoli
RASTER_RESOLUTION = 30 # Target resolution in meters (e.g., 30m for CartoDEM)

# Ensure processed directories exist
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
FACTORS_DIR.mkdir(parents=True, exist_ok=True)