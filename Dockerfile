# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8080

# Set work directory
WORKDIR /app

# Install system dependencies (build-essential for numpy/pandas compilation fallbacks)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install python dependencies
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY skills/ /app/skills/
COPY credit_risk_workflow/ /app/credit_risk_workflow/
COPY mcp_server.py generate_db.py run_workflow.py /app/

# Generate and seed the SQLite database at build time
RUN python generate_db.py

# Expose the API server port
EXPOSE 8080

# Run the ADK FastAPI server with Web UI enabled by default.
# It dynamically binds to the PORT environment variable provided by Google Cloud Run.
CMD ["sh", "-c", "adk api_server --host 0.0.0.0 --port ${PORT} --with_ui ./credit_risk_workflow"]
