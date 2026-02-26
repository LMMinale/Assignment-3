FROM python:3.11-slim

# Create non-root user for security
RUN adduser --disabled-password --gecos "" appuser

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY main.py .

# Switch to non-root user
USER appuser

EXPOSE 8000

# Render injects $PORT automatically
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
