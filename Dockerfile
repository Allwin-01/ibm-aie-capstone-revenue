# Use a minimal Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies with a longer timeout
COPY requirements.txt .
RUN pip install --no-cache-dir --default-timeout=120 -r requirements.txt

# Copy application code and necessary folders for the web app
COPY revenue_forecaster/ revenue_forecaster/
COPY data/ data/
COPY templates/ templates/
COPY static/ static/
COPY monitoring/ monitoring/

# Expose the port
EXPOSE 8080

# Start the app with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--timeout", "600", "revenue_forecaster.app:app"]