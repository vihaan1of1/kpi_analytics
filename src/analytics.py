"""
analytics.py
------------
Core data analytics engine for the KPI Analytics Application.

Responsibilities:
  - Load and validate the CSV dataset using pandas
  - Provide all unique KPI names
  - Query KPI values by KPI Name, Technology, and Circle
  - Provide KPI autocomplete suggestions (bonus feature)

All functions are pure data operations with no I/O or printing.
The CLI layer (main.py / utils.py) handles all display logic.
"""

import logging
import pandas as pd
from typing import Optional

from config import (
    DATASET_PATH,
    COL_TECH,
    COL_KPI_NAME,
    COL_DATE,
    COL_TIME_GRANULARITY,
    COL_UNIT,
    CIRCLE_COLUMNS,
    MAX_AUTOCOMPLETE_SUGGESTIONS,
    ERR_KPI_NOT_FOUND,
    ERR_TECH_NOT_FOUND,
    ERR_CIRCLE_NOT_FOUND,
    ERR_NO_DATA,
    ERR_DATASET_NOT_FOUND,
)

# Module-level logger — inherits root logger configuration set up in main.py
logger = logging.getLogger(__name__)


def load_dataset() -> pd.DataFrame:
    """
    Load the telecom KPI dataset from the configured CSV path.

    Performs basic validation on load:
      - Checks file exists before attempting to read
      - Confirms required columns are present
      - Strips leading/trailing whitespace from string columns

    Returns
    -------
    pd.DataFrame
        The fully loaded and cleaned dataset.

    Raises
    ------
    FileNotFoundError
        If the dataset CSV does not exist at the configured path.
    ValueError
        If required columns are missing from the CSV.
    """
    logger.debug("Attempting to load dataset from: %s", DATASET_PATH)

    # Verify the file exists before pandas tries to open it
    if not DATASET_PATH.exists():
        logger.error("Dataset file not found: %s", DATASET_PATH)
        raise FileNotFoundError(ERR_DATASET_NOT_FOUND)

    try:
        df = pd.read_csv(DATASET_PATH, dtype=str)  # Read all as str first for cleaning
        logger.info("Dataset loaded: %d rows × %d columns", len(df), len(df.columns))
    except Exception as exc:
        logger.error("Failed to read CSV: %s", exc)
        raise

    # --- Validate required columns exist ---
    required_cols = [COL_TECH, COL_KPI_NAME, COL_DATE] + CIRCLE_COLUMNS
    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")

    # --- Strip whitespace from all string columns ---
    str_cols = df.select_dtypes(include="object").columns
    df[str_cols] = df[str_cols].apply(lambda col: col.str.strip())

    # --- Convert circle columns back to numeric after stripping ---
    for circle in CIRCLE_COLUMNS:
        df[circle] = pd.to_numeric(df[circle], errors="coerce")

    logger.debug("Dataset cleaned and ready.")
    return df


def get_unique_kpi_names(df: pd.DataFrame) -> list[str]:
    """
    Return a sorted list of all unique KPI names in the dataset.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset.

    Returns
    -------
    list[str]
        Alphabetically sorted list of unique KPI names.
    """
    kpi_names = (
        df[COL_KPI_NAME]
        .dropna()
        .unique()
        .tolist()
    )
    kpi_names_sorted = sorted(kpi_names, key=str.casefold)
    logger.debug("Found %d unique KPI names.", len(kpi_names_sorted))
    return kpi_names_sorted


def get_unique_technologies(df: pd.DataFrame) -> list[str]:
    """
    Return a sorted list of all unique technology values in the dataset.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset.

    Returns
    -------
    list[str]
        Sorted list of unique technology strings.
    """
    techs = df[COL_TECH].dropna().unique().tolist()
    return sorted(techs, key=str.casefold)


def query_kpi(
    df: pd.DataFrame,
    kpi_name: str,
    technology: str,
    circle: str,
) -> dict:
    """
    Query KPI values for a given KPI Name, Technology, and Circle.

    Searching is fully case-insensitive for all three inputs.

    The dataset is wide-format: each Circle is its own column.
    A query filters rows by KPI Name + Technology, then reads
    the value from the Circle column.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset.
    kpi_name : str
        The KPI name to search for (case-insensitive).
    technology : str
        The technology to filter by, e.g. '2G', '4G' (case-insensitive).
    circle : str
        The circle code to read the value from, e.g. 'APR' (case-insensitive).

    Returns
    -------
    dict with keys:
        "status"  : "ok" | "error"
        "error"   : error message string (only when status == "error")
        "results" : list of result row dicts (only when status == "ok")
        "kpi_name_matched"  : the matched KPI name as it appears in data
        "tech_matched"      : the matched technology string
        "circle_matched"    : the matched circle column name (uppercase)
        "unit"    : unit of measurement string

    Examples
    --------
    >>> result = query_kpi(df, "voice dcr", "2g", "apr")
    >>> result["status"]
    'ok'
    """
    logger.info(
        "Query received — KPI: '%s' | Tech: '%s' | Circle: '%s'",
        kpi_name, technology, circle,
    )

    # ------------------------------------------------------------------
    # Step 1: Normalise inputs to lowercase for comparison
    # ------------------------------------------------------------------
    kpi_input = kpi_name.strip().casefold()
    tech_input = technology.strip().casefold()
    circle_input = circle.strip().casefold()

    # ------------------------------------------------------------------
    # Step 2: Validate KPI Name (case-insensitive match)
    # ------------------------------------------------------------------
    # Build a lowercase → original name mapping
    kpi_map = {k.casefold(): k for k in df[COL_KPI_NAME].dropna().unique()}

    if kpi_input not in kpi_map:
        logger.warning("KPI not found: '%s'", kpi_name)
        return {"status": "error", "error": ERR_KPI_NOT_FOUND}

    kpi_matched = kpi_map[kpi_input]  # Exact original casing from data

    # ------------------------------------------------------------------
    # Step 3: Validate Technology (case-insensitive match)
    # ------------------------------------------------------------------
    tech_map = {t.casefold(): t for t in df[COL_TECH].dropna().unique()}

    if tech_input not in tech_map:
        logger.warning("Technology not found: '%s'", technology)
        return {"status": "error", "error": ERR_TECH_NOT_FOUND}

    tech_matched = tech_map[tech_input]

    # ------------------------------------------------------------------
    # Step 4: Validate Circle (case-insensitive match against column names)
    # ------------------------------------------------------------------
    circle_map = {c.casefold(): c for c in CIRCLE_COLUMNS}

    if circle_input not in circle_map:
        logger.warning("Circle not found: '%s'", circle)
        return {"status": "error", "error": ERR_CIRCLE_NOT_FOUND}

    circle_matched = circle_map[circle_input]  # e.g. "apr" → "APR"

    # ------------------------------------------------------------------
    # Step 5: Filter dataframe by KPI Name AND Technology
    # ------------------------------------------------------------------
    mask = (
        (df[COL_KPI_NAME].str.casefold() == kpi_input) &
        (df[COL_TECH].str.casefold() == tech_input)
    )
    filtered = df[mask].copy()

    if filtered.empty:
        logger.warning(
            "No rows found for KPI='%s', Tech='%s'", kpi_matched, tech_matched
        )
        return {"status": "error", "error": ERR_NO_DATA}

    # ------------------------------------------------------------------
    # Step 6: Extract Circle column value(s) + context columns
    # ------------------------------------------------------------------
    # Retrieve unit of measurement (may vary per row, take first non-null)
    unit_series = filtered[COL_UNIT] if COL_UNIT in filtered.columns else pd.Series()
    unit = unit_series.dropna().iloc[0] if not unit_series.dropna().empty else "N/A"

    # Build result rows — one per date/granularity combination
    results = []
    for _, row in filtered.iterrows():
        raw_value = row[circle_matched]
        # Format numeric value cleanly
        if pd.isna(raw_value):
            display_value = "N/A"
        elif float(raw_value) == int(float(raw_value)):
            # Show as integer if no decimal part (e.g. 154.0 → 154)
            display_value = str(int(float(raw_value)))
        else:
            display_value = f"{float(raw_value):,.2f}"

        results.append({
            "date": row.get(COL_DATE, "N/A"),
            "granularity": row.get(COL_TIME_GRANULARITY, "N/A"),
            "value": display_value,
            "raw_value": raw_value,
        })

    logger.info(
        "Query successful — KPI='%s', Tech='%s', Circle='%s', %d row(s) returned.",
        kpi_matched, tech_matched, circle_matched, len(results),
    )

    return {
        "status": "ok",
        "kpi_name_matched": kpi_matched,
        "tech_matched": tech_matched,
        "circle_matched": circle_matched,
        "unit": unit,
        "results": results,
    }


def get_autocomplete_suggestions(
    df: pd.DataFrame,
    partial: str,
    max_results: int = MAX_AUTOCOMPLETE_SUGGESTIONS,
) -> list[str]:
    """
    Return KPI names that contain the partial search string (case-insensitive).

    Used by the bonus autocomplete feature: the user types a partial
    KPI name and sees matching suggestions before committing to a query.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset.
    partial : str
        The partial string to search for within KPI names.
    max_results : int
        Maximum number of suggestions to return (default from config).

    Returns
    -------
    list[str]
        List of matching KPI name strings, up to max_results.

    Examples
    --------
    >>> get_autocomplete_suggestions(df, "radio")
    ['Radio Network Availability - Customer Perceived',
     'No of cells with Radio availability < 99.7%']
    """
    if not partial or not partial.strip():
        return []

    needle = partial.strip().casefold()
    all_kpis = get_unique_kpi_names(df)

    # Find all KPI names that contain the partial string anywhere
    matches = [kpi for kpi in all_kpis if needle in kpi.casefold()]

    logger.debug(
        "Autocomplete for '%s': %d match(es) found.", partial, len(matches)
    )
    return matches[:max_results]
