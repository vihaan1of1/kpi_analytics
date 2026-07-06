"""
app.py
------
Flask REST API for the KPI Analytics Application (Bonus Feature).

Exposes the same analytics engine used by the CLI as HTTP endpoints,
allowing the application to be queried programmatically or via a browser.

Endpoints
---------
  GET /kpis
      Returns all unique KPI names as a JSON list.

  GET /kpi?name=<kpi>&tech=<tech>&circle=<circle>
      Returns KPI values for the given combination.
      All query parameters are case-insensitive.

  GET /health
      Health check endpoint — confirms the API is up and dataset is loaded.

Usage
-----
  From the project root:
    python app.py

  Then query from a browser or curl:
    curl http://localhost:5000/kpis
    curl "http://localhost:5000/kpi?name=Voice+DCR&tech=2G&circle=APR"
"""

import logging
import sys
from pathlib import Path

# Path bootstrap so Flask app can import src modules
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from flask import Flask, jsonify, request, abort
import analytics
from config import APP_NAME, APP_VERSION, LOG_FORMAT, LOG_DATE_FORMAT, LOGS_DIR, LOG_PATH

# ---------------------------------------------------------------------------
# Logging Setup for Flask app
# ---------------------------------------------------------------------------

LOGS_DIR.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format=LOG_FORMAT,
    datefmt=LOG_DATE_FORMAT,
    handlers=[
        logging.FileHandler(LOG_PATH, mode="a", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Flask App Initialisation
# ---------------------------------------------------------------------------

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False  # Preserve key order in responses

# ---------------------------------------------------------------------------
# Load Dataset Once at Startup
# ---------------------------------------------------------------------------

try:
    df = analytics.load_dataset()
    logger.info("Flask API: dataset loaded — %d rows.", len(df))
except Exception as exc:
    logger.critical("Flask API: failed to load dataset: %s", exc)
    df = None


# ---------------------------------------------------------------------------
# Helper: dataset guard
# ---------------------------------------------------------------------------

def require_dataset():
    """Abort with 503 if the dataset failed to load."""
    if df is None:
        abort(503, description="Dataset not available. Check server logs.")


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health_check():
    """
    Health check endpoint.

    Returns
    -------
    JSON
        {"status": "ok", "dataset_loaded": true, "rows": N}
    """
    return jsonify({
        "status": "ok",
        "app": APP_NAME,
        "version": APP_VERSION,
        "dataset_loaded": df is not None,
        "rows": len(df) if df is not None else 0,
    })


@app.route("/kpis", methods=["GET"])
def list_kpis():
    """
    Return all unique KPI names.

    Query Parameters (optional)
    ---------------------------
    search : str
        Filter KPI names containing this substring (case-insensitive).

    Returns
    -------
    JSON
        {"count": N, "kpi_names": [...]}

    Examples
    --------
    GET /kpis
    GET /kpis?search=radio
    """
    require_dataset()

    search_term = request.args.get("search", "").strip()
    logger.info("GET /kpis — search='%s'", search_term)

    if search_term:
        # Autocomplete/filter mode
        kpi_names = analytics.get_autocomplete_suggestions(df, search_term)
    else:
        kpi_names = analytics.get_unique_kpi_names(df)

    return jsonify({
        "count": len(kpi_names),
        "kpi_names": kpi_names,
    })


@app.route("/kpi", methods=["GET"])
def query_kpi():
    """
    Query KPI value by name, technology, and circle.

    Query Parameters (all required)
    --------------------------------
    name   : str  — KPI name (case-insensitive)
    tech   : str  — Technology, e.g. '2G', '4G' (case-insensitive)
    circle : str  — Circle code, e.g. 'APR', 'DEL' (case-insensitive)

    Returns
    -------
    JSON (success)
        {
          "status": "ok",
          "kpi_name": "...",
          "technology": "...",
          "circle": "...",
          "unit": "...",
          "results": [
            {"date": "...", "granularity": "...", "value": "..."},
            ...
          ]
        }

    JSON (error)
        {"status": "error", "message": "..."}

    HTTP Status Codes
    -----------------
    200 — success or business-logic error (KPI not found, etc.)
    400 — missing required query parameters
    503 — dataset not available

    Examples
    --------
    GET /kpi?name=Voice+DCR&tech=2G&circle=APR
    GET /kpi?name=total%20voice%20traffic&tech=2g&circle=mum
    """
    require_dataset()

    # Validate required parameters are present
    kpi_name = request.args.get("name", "").strip()
    technology = request.args.get("tech", "").strip()
    circle = request.args.get("circle", "").strip()

    missing = []
    if not kpi_name:
        missing.append("name")
    if not technology:
        missing.append("tech")
    if not circle:
        missing.append("circle")

    if missing:
        return jsonify({
            "status": "error",
            "message": f"Missing required query parameter(s): {', '.join(missing)}",
            "usage": "/kpi?name=<kpi_name>&tech=<technology>&circle=<circle>",
        }), 400

    logger.info(
        "GET /kpi — name='%s' | tech='%s' | circle='%s'",
        kpi_name, technology, circle,
    )

    result = analytics.query_kpi(df, kpi_name, technology, circle)

    if result["status"] == "error":
        return jsonify({
            "status": "error",
            "message": result["error"],
        }), 200  # Business-logic errors return 200 per REST convention

    return jsonify({
        "status": "ok",
        "kpi_name": result["kpi_name_matched"],
        "technology": result["tech_matched"],
        "circle": result["circle_matched"],
        "unit": result["unit"],
        "result_count": len(result["results"]),
        "results": result["results"],
    })


@app.route("/technologies", methods=["GET"])
def list_technologies():
    """
    Return all unique technology values in the dataset.

    Returns
    -------
    JSON
        {"technologies": ["2G", "4G", "2G/4G", "2G/4G/5G"]}
    """
    require_dataset()
    techs = analytics.get_unique_technologies(df)
    return jsonify({"technologies": techs})


@app.route("/circles", methods=["GET"])
def list_circles():
    """
    Return all valid circle codes.

    Returns
    -------
    JSON
        {"circles": ["APR", "ASM", ...]}
    """
    from config import CIRCLE_COLUMNS
    return jsonify({"circles": CIRCLE_COLUMNS})


# ---------------------------------------------------------------------------
# Error Handlers
# ---------------------------------------------------------------------------

@app.errorhandler(400)
def bad_request(error):
    return jsonify({"status": "error", "message": str(error.description)}), 400


@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "message": "Endpoint not found.",
        "available_endpoints": ["/health", "/kpis", "/kpi", "/technologies", "/circles"],
    }), 404


@app.errorhandler(503)
def service_unavailable(error):
    return jsonify({"status": "error", "message": str(error.description)}), 503


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("Starting Flask API on http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
