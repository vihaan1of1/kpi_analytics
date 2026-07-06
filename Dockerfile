# ============================================================
# Dockerfile — KPI Analytics Application
# ============================================================
# Builds a lightweight Python container that can run either:
#   - The CLI application (default)
#   - The Flask REST API
#
# Build:
#   docker build -t kpi-analytics .
#
# Run CLI:
#   docker run -it kpi-analytics
#
# Run Flask API:
#   docker run -p 5000:5000 kpi-analytics python app.py
# ============================================================

# Use official slim Python 3.12 image (smaller than full image)
FROM python:3.12-slim

# --- Metadata ---
LABEL maintainer="KPI Analytics Team"
LABEL version="1.0.0"
LABEL description="Telecom KPI Analytics CLI and REST API"

# --- Set working directory inside container ---
WORKDIR /app

# --- Install system dependencies ---
# gcc needed for some pandas builds on slim images
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# --- Copy dependency file first (leverages Docker layer cache) ---
# If requirements.txt hasn't changed, this layer is reused on rebuild
COPY requirements.txt .

# --- Install Python dependencies ---
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# --- Copy project source code ---
COPY src/ ./src/
COPY app.py .
COPY data/ ./data/

# --- Create logs and screenshots directories ---
RUN mkdir -p logs screenshots

# --- Environment variables ---
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# --- Expose Flask API port (only used when running app.py) ---
EXPOSE 5000

# --- Default command: run the CLI application ---
CMD ["python", "src/main.py"]
