"""
config.py
---------
Central configuration module for the KPI Analytics Application.

This module is the single source of truth for all constants, file paths,
column definitions, and settings used across the project. No magic strings
or hard-coded values should exist anywhere else in the codebase.

All paths are resolved using pathlib.Path so the application works
identically on Windows (local dev), macOS, and Linux (AWS EC2).
"""

from pathlib import Path
from typing import Final

# ---------------------------------------------------------------------------
# Application Metadata
# ---------------------------------------------------------------------------

APP_NAME: Final[str] = "KPI ANALYTICS APPLICATION"
APP_VERSION: Final[str] = "1.0.0"
APP_AUTHOR: Final[str] = "Telecom KPI Analytics Team"

# ---------------------------------------------------------------------------
# Directory Layout
# src/config.py sits inside  kpi_analytics/src/
# so BASE_DIR is  kpi_analytics/
# ---------------------------------------------------------------------------

# Resolve absolute path of this file, then go one level up to reach project root
SRC_DIR: Final[Path] = Path(__file__).resolve().parent          # kpi_analytics/src/
BASE_DIR: Final[Path] = SRC_DIR.parent                          # kpi_analytics/

DATA_DIR: Final[Path] = BASE_DIR / "data"
LOGS_DIR: Final[Path] = BASE_DIR / "logs"
SCREENSHOTS_DIR: Final[Path] = BASE_DIR / "screenshots"

# ---------------------------------------------------------------------------
# Dataset Path
# ---------------------------------------------------------------------------

DATASET_FILENAME: Final[str] = "dataset.csv"
DATASET_PATH: Final[Path] = DATA_DIR / DATASET_FILENAME

# ---------------------------------------------------------------------------
# CSV Column Name Constants
# Using constants avoids typos and makes refactoring trivial.
# ---------------------------------------------------------------------------

COL_TECH: Final[str] = "TECH"
COL_CATEGORY: Final[str] = "CATEGORY"
COL_KPI_NAME: Final[str] = "KPI NAME"
COL_TIME_GRANULARITY: Final[str] = "TIME GRANULARITY"
COL_NETWORK_GRANULARITY: Final[str] = "NETWORK ELEMENT GRANULARITY"
COL_UNIT: Final[str] = "UNIT OF MEASUREMENT"
COL_DATE: Final[str] = "Date"

# ---------------------------------------------------------------------------
# Circle Columns
# Each circle is a separate column in the wide-format dataset.
# These are the 23 telecom circles covered by the report.
# ---------------------------------------------------------------------------

CIRCLE_COLUMNS: Final[list[str]] = [
    "APR",   # Andhra Pradesh
    "ASM",   # Assam
    "BIH",   # Bihar
    "CHN",   # Chennai
    "DEL",   # Delhi
    "GUJ",   # Gujarat
    "HAR",   # Haryana
    "HPR",   # Himachal Pradesh
    "JNK",   # Jammu & Kashmir
    "KAR",   # Karnataka
    "KER",   # Kerala
    "KOL",   # Kolkata
    "MAH",   # Maharashtra
    "MPCG",  # Madhya Pradesh & Chhattisgarh
    "MUM",   # Mumbai
    "NES",   # North East States
    "ODI",   # Odisha
    "PNB",   # Punjab
    "RAJ",   # Rajasthan
    "ROB",   # Rest of Bengal
    "TNC",   # Tamil Nadu (Chennai excluded)
    "UPE",   # Uttar Pradesh East
    "UPW",   # Uttar Pradesh West
]

# ---------------------------------------------------------------------------
# Valid Technology Values
# ---------------------------------------------------------------------------

VALID_TECHNOLOGIES: Final[list[str]] = [
    "2G",
    "4G",
    "2G/4G",
    "2G/4G/5G",
]

# ---------------------------------------------------------------------------
# Logging Configuration
# ---------------------------------------------------------------------------

LOG_FILENAME: Final[str] = "app.log"
LOG_PATH: Final[Path] = LOGS_DIR / LOG_FILENAME

# Log format: timestamp | level | module | message
LOG_FORMAT: Final[str] = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
LOG_DATE_FORMAT: Final[str] = "%Y-%m-%d %H:%M:%S"

# Log to both file and console
LOG_LEVEL_FILE: Final[str] = "DEBUG"    # File captures everything
LOG_LEVEL_CONSOLE: Final[str] = "INFO"  # Console shows INFO and above

# ---------------------------------------------------------------------------
# CLI Display Settings
# ---------------------------------------------------------------------------

# Menu option constants — avoids bare integers scattered in main.py
MENU_LIST_KPIS: Final[str] = "1"
MENU_QUERY_KPI: Final[str] = "2"
MENU_EXIT: Final[str] = "3"

DIVIDER: Final[str] = "=" * 60
THIN_DIVIDER: Final[str] = "-" * 60

# Maximum KPI autocomplete suggestions to show
MAX_AUTOCOMPLETE_SUGGESTIONS: Final[int] = 10

# ---------------------------------------------------------------------------
# Error Messages
# ---------------------------------------------------------------------------

ERR_KPI_NOT_FOUND: Final[str] = (
    "KPI not found. Please select a KPI from the available list."
)
ERR_TECH_NOT_FOUND: Final[str] = "Technology not found."
ERR_CIRCLE_NOT_FOUND: Final[str] = "Circle not found."
ERR_NO_DATA: Final[str] = "No data found for the given combination."
ERR_DATASET_NOT_FOUND: Final[str] = (
    f"Dataset not found at: {DATASET_PATH}\n"
    "Please ensure 'dataset.csv' exists in the data/ directory."
)
