"""
utils.py
--------
Display, input, and formatting utilities for the KPI Analytics CLI.

Responsibilities:
  - Render the main menu and dividers
  - Prompt the user for inputs with validation
  - Pretty-print KPI lists and query results
  - Display error and info messages with consistent formatting
  - Never perform any data logic (that belongs in analytics.py)
"""

import logging
from typing import Optional

from config import (
    APP_NAME,
    APP_VERSION,
    DIVIDER,
    THIN_DIVIDER,
    MENU_LIST_KPIS,
    MENU_QUERY_KPI,
    MENU_EXIT,
    CIRCLE_COLUMNS,
)

# Module-level logger
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Menu & Header Display
# ---------------------------------------------------------------------------

def display_header() -> None:
    """
    Print the application header banner to stdout.

    Called once at application startup.
    """
    print()
    print(DIVIDER)
    print(f"  {APP_NAME}")
    print(f"  Version {APP_VERSION}")
    print(DIVIDER)
    print()


def display_menu() -> None:
    """
    Print the main menu options to stdout.

    Called at the start of every loop iteration so the user
    always sees the menu after each action completes.
    """
    print(DIVIDER)
    print("  MAIN MENU")
    print(THIN_DIVIDER)
    print("  1. List Available KPI Names")
    print("  2. Query KPI Value")
    print("  3. Exit")
    print(DIVIDER)


# ---------------------------------------------------------------------------
# Input Prompts
# ---------------------------------------------------------------------------

def prompt_menu_choice() -> str:
    """
    Prompt the user to enter a menu choice and return it stripped.

    Returns
    -------
    str
        The raw user input (stripped). Caller handles validation.
    """
    try:
        choice = input("\n  Enter Choice [1/2/3]: ").strip()
        logger.debug("Menu choice entered: '%s'", choice)
        return choice
    except (EOFError, KeyboardInterrupt):
        # Gracefully handle Ctrl+C or piped input ending
        print()
        logger.info("User interrupted input.")
        return MENU_EXIT  # Treat as Exit


def prompt_kpi_name() -> str:
    """
    Prompt the user for a KPI name and return it stripped.

    Returns
    -------
    str
        The raw KPI name input (stripped). Empty string if user presses Enter.
    """
    try:
        value = input("\n  Enter KPI Name: ").strip()
        logger.debug("KPI name entered: '%s'", value)
        return value
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def prompt_technology() -> str:
    """
    Prompt the user for a Technology value and return it stripped.

    Returns
    -------
    str
        The raw technology input (stripped).
    """
    try:
        value = input("  Enter Technology (e.g. 2G, 4G): ").strip()
        logger.debug("Technology entered: '%s'", value)
        return value
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def prompt_circle() -> str:
    """
    Prompt the user for a Circle code and return it stripped.

    Returns
    -------
    str
        The raw circle input (stripped).
    """
    try:
        value = input("  Enter Circle (e.g. APR, DEL, MUM): ").strip()
        logger.debug("Circle entered: '%s'", value)
        return value
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def prompt_autocomplete_search() -> str:
    """
    Prompt the user for a partial KPI name for autocomplete suggestions.

    Returns
    -------
    str
        The partial search string entered by the user.
    """
    try:
        value = input(
            "\n  [Autocomplete] Type part of a KPI name to see suggestions\n"
            "  (or press Enter to skip): "
        ).strip()
        logger.debug("Autocomplete search term: '%s'", value)
        return value
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


# ---------------------------------------------------------------------------
# Display: KPI List
# ---------------------------------------------------------------------------

def display_kpi_list(kpi_names: list[str]) -> None:
    """
    Print all available KPI names in a numbered list.

    Parameters
    ----------
    kpi_names : list[str]
        Sorted list of unique KPI name strings.
    """
    print()
    print(DIVIDER)
    print(f"  AVAILABLE KPI NAMES ({len(kpi_names)} total)")
    print(THIN_DIVIDER)

    for index, name in enumerate(kpi_names, start=1):
        # Pad index for clean alignment up to 999
        print(f"  {index:>3}. {name}")

    print(DIVIDER)
    print()
    logger.info("Displayed %d KPI names to user.", len(kpi_names))


# ---------------------------------------------------------------------------
# Display: Query Results
# ---------------------------------------------------------------------------

def display_query_result(result: dict) -> None:
    """
    Pretty-print the result of a KPI query.

    Handles both successful results (status == 'ok') and
    error results (status == 'error') in a unified way.

    Parameters
    ----------
    result : dict
        The dict returned by analytics.query_kpi().
    """
    print()

    if result["status"] == "error":
        display_error(result["error"])
        return

    # --- Successful result ---
    kpi = result["kpi_name_matched"]
    tech = result["tech_matched"]
    circle = result["circle_matched"]
    unit = result["unit"]
    rows = result["results"]

    print(DIVIDER)
    print("  QUERY RESULT")
    print(THIN_DIVIDER)
    print(f"  KPI Name   : {kpi}")
    print(f"  Technology : {tech}")
    print(f"  Circle     : {circle}")
    print(f"  Unit       : {unit}")
    print(THIN_DIVIDER)

    if not rows:
        print("  No data rows found.")
    else:
        # Table header
        print(f"  {'Date':<15} {'Granularity':<12} {'Value':>15}")
        print(f"  {'-'*15} {'-'*12} {'-'*15}")
        for row in rows:
            print(
                f"  {row['date']:<15} "
                f"{row['granularity']:<12} "
                f"{row['value']:>15}"
            )

    print(DIVIDER)
    print()


# ---------------------------------------------------------------------------
# Display: Autocomplete Suggestions
# ---------------------------------------------------------------------------

def display_autocomplete_suggestions(suggestions: list[str], partial: str) -> None:
    """
    Print autocomplete KPI name suggestions to stdout.

    Parameters
    ----------
    suggestions : list[str]
        List of matching KPI names.
    partial : str
        The search term the user entered (used in the heading).
    """
    print()
    if not suggestions:
        print(f"  No KPI names matching '{partial}' found.")
        return

    print(THIN_DIVIDER)
    print(f"  Suggestions for '{partial}' ({len(suggestions)} match(es)):")
    print(THIN_DIVIDER)
    for i, name in enumerate(suggestions, start=1):
        print(f"  {i:>2}. {name}")
    print(THIN_DIVIDER)
    print()


# ---------------------------------------------------------------------------
# Display: Available Circles and Technologies
# ---------------------------------------------------------------------------

def display_available_circles() -> None:
    """
    Print the list of valid circle codes as a quick reference for the user.
    Called before the circle input prompt in the query flow.
    """
    circles_str = "  " + " | ".join(CIRCLE_COLUMNS)
    print()
    print("  Available Circles:")
    print(circles_str)


def display_available_technologies(technologies: list[str]) -> None:
    """
    Print the list of valid technology values as a quick reference.

    Parameters
    ----------
    technologies : list[str]
        List of unique technology strings from the dataset.
    """
    techs_str = " | ".join(technologies)
    print(f"  Available Technologies: {techs_str}")


# ---------------------------------------------------------------------------
# Display: Messages
# ---------------------------------------------------------------------------

def display_error(message: str) -> None:
    """
    Print a formatted error message to stdout.

    Parameters
    ----------
    message : str
        The error message to display.
    """
    print(f"\n  [ERROR] {message}\n")
    logger.error("Displayed error to user: %s", message)


def display_info(message: str) -> None:
    """
    Print a formatted informational message to stdout.

    Parameters
    ----------
    message : str
        The info message to display.
    """
    print(f"\n  [INFO] {message}\n")
    logger.info(message)


def display_exit_message() -> None:
    """
    Print the goodbye message when the user exits the application.
    """
    print()
    print(DIVIDER)
    print("  Thank you for using KPI Analytics Application.")
    print("  Goodbye!")
    print(DIVIDER)
    print()
