"""
main.py
-------
Entry point for the KPI Analytics Command Line Application.

Responsibilities:
  - Configure the logging system (file + console handlers)
  - Load the dataset once at startup
  - Run the main interactive menu loop
  - Dispatch user choices to the correct handler functions
  - Ensure the application never crashes due to user input

Usage
-----
  From the project root directory:
    python src/main.py

  Or from within the src/ directory:
    python main.py
"""

import logging
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Path bootstrap: allow running from any directory
# Adds the src/ directory to sys.path so sibling imports work.
# ---------------------------------------------------------------------------
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

# ---------------------------------------------------------------------------
# Local imports (after path bootstrap)
# ---------------------------------------------------------------------------
from config import (
    APP_NAME,
    LOGS_DIR,
    LOG_PATH,
    LOG_FORMAT,
    LOG_DATE_FORMAT,
    LOG_LEVEL_FILE,
    LOG_LEVEL_CONSOLE,
    MENU_LIST_KPIS,
    MENU_QUERY_KPI,
    MENU_EXIT,
)
import analytics
import utils


# ---------------------------------------------------------------------------
# Logging Setup
# ---------------------------------------------------------------------------

def setup_logging() -> None:
    """
    Configure the root logger with two handlers:
      1. FileHandler  → logs/app.log  (DEBUG level and above)
      2. StreamHandler → console      (INFO level and above)

    This function must be called before any other module emits log messages.
    """
    # Ensure the logs directory exists
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

    # Root logger captures everything; handlers filter independently
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

    # --- File Handler (DEBUG+) ---
    file_handler = logging.FileHandler(LOG_PATH, mode="a", encoding="utf-8")
    file_handler.setLevel(getattr(logging, LOG_LEVEL_FILE))
    file_handler.setFormatter(formatter)

    # --- Console Handler (INFO+) ---
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, LOG_LEVEL_CONSOLE))
    console_handler.setFormatter(formatter)

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


# Module logger — used only in main.py
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Handler: List KPI Names
# ---------------------------------------------------------------------------

def handle_list_kpis(df) -> None:
    """
    Handle menu option 1: display all unique KPI names.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset (passed in, not reloaded each call).
    """
    logger.info("User selected: List Available KPI Names")

    # Bonus: offer autocomplete search within the list
    partial = utils.prompt_autocomplete_search()

    if partial:
        # Show suggestions for the partial term entered
        suggestions = analytics.get_autocomplete_suggestions(df, partial)
        utils.display_autocomplete_suggestions(suggestions, partial)
    else:
        # Show full list if user skipped autocomplete
        kpi_names = analytics.get_unique_kpi_names(df)
        utils.display_kpi_list(kpi_names)


# ---------------------------------------------------------------------------
# Handler: Query KPI Value
# ---------------------------------------------------------------------------

def handle_query_kpi(df) -> None:
    """
    Handle menu option 2: prompt for KPI Name, Technology, Circle,
    then display the matching values.

    All validation is done inside analytics.query_kpi().
    This function only collects inputs and hands them off.

    Parameters
    ----------
    df : pd.DataFrame
        The loaded dataset.
    """
    logger.info("User selected: Query KPI Value")

    print()
    print("  ── Query KPI Value ──────────────────────────────────")
    print("  Tip: Searching is case-insensitive (apr = APR = Apr)")
    print()

    # --- Collect KPI Name ---
    # Offer autocomplete suggestions first so user can see exact KPI names
    partial = utils.prompt_autocomplete_search()
    if partial:
        suggestions = analytics.get_autocomplete_suggestions(df, partial)
        utils.display_autocomplete_suggestions(suggestions, partial)

    kpi_name = utils.prompt_kpi_name()
    if not kpi_name:
        utils.display_error("KPI Name cannot be empty.")
        logger.warning("User submitted empty KPI name.")
        return

    # --- Collect Technology ---
    techs = analytics.get_unique_technologies(df)
    utils.display_available_technologies(techs)
    technology = utils.prompt_technology()
    if not technology:
        utils.display_error("Technology cannot be empty.")
        logger.warning("User submitted empty technology.")
        return

    # --- Collect Circle ---
    utils.display_available_circles()
    circle = utils.prompt_circle()
    if not circle:
        utils.display_error("Circle cannot be empty.")
        logger.warning("User submitted empty circle.")
        return

    # --- Log inputs before querying ---
    logger.info(
        "Query inputs — KPI: '%s' | Tech: '%s' | Circle: '%s'",
        kpi_name, technology, circle,
    )

    # --- Execute query ---
    result = analytics.query_kpi(df, kpi_name, technology, circle)

    # --- Display result ---
    utils.display_query_result(result)


# ---------------------------------------------------------------------------
# Main Application Loop
# ---------------------------------------------------------------------------

def main() -> None:
    """
    Application entry point.

    Sets up logging, loads the dataset once, then enters the
    interactive menu loop. Continues until the user selects Exit.

    The try/except around the entire loop ensures the application
    never crashes due to unexpected errors — it logs the error
    and continues running.
    """
    # 1. Initialise logging first — before any other output
    setup_logging()
    logger.info("=" * 50)
    logger.info("Application started: %s", APP_NAME)
    logger.info("=" * 50)

    # 2. Display welcome banner
    utils.display_header()

    # 3. Load dataset once at startup (not on every query)
    try:
        df = analytics.load_dataset()
        utils.display_info(
            f"Dataset loaded successfully — {len(df):,} records ready."
        )
    except FileNotFoundError as exc:
        utils.display_error(str(exc))
        logger.critical("Cannot start application: dataset not found. Exiting.")
        sys.exit(1)
    except Exception as exc:
        utils.display_error(f"Failed to load dataset: {exc}")
        logger.critical("Unexpected error loading dataset: %s", exc, exc_info=True)
        sys.exit(1)

    # 4. Main menu loop
    while True:
        try:
            utils.display_menu()
            choice = utils.prompt_menu_choice()
            logger.info("User menu choice: '%s'", choice)

            if choice == MENU_LIST_KPIS:
                handle_list_kpis(df)

            elif choice == MENU_QUERY_KPI:
                handle_query_kpi(df)

            elif choice == MENU_EXIT:
                utils.display_exit_message()
                logger.info("User selected Exit. Application shutting down.")
                break

            else:
                # Invalid menu input — inform and loop again (never crash)
                utils.display_error(
                    f"Invalid choice '{choice}'. Please enter 1, 2, or 3."
                )
                logger.warning("Invalid menu choice entered: '%s'", choice)

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully anywhere in the loop
            print()
            utils.display_exit_message()
            logger.info("Application terminated by KeyboardInterrupt (Ctrl+C).")
            break

        except Exception as exc:
            # Catch-all: log the full traceback but keep the app running
            utils.display_error(
                f"An unexpected error occurred: {exc}\n"
                "  The application will continue. Please try again."
            )
            logger.error(
                "Unhandled exception in main loop: %s", exc, exc_info=True
            )


# ---------------------------------------------------------------------------
# Entry Guard
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    main()
