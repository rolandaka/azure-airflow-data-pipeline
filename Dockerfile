FROM python:3.11-slim

# Prevent python from writing .pyc files and buffer stdout/stderr for clean logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

# 1. Install dependencies first to leverage Docker layer caching
COPY pyproject.toml .

# 2. Install dependencies (create a dummy src/ so pip can read metadata)
RUN mkdir -p src && \
    pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

# 3. Copy actual source code afterward so edits only rebuild this layer
COPY src/ ./src/

# Reinstall the local package in no-deps mode
RUN pip install --no-cache-dir --no-deps .

# Create a non-root user for security and ensure data directory permissions
RUN useradd -m appuser && mkdir -p /app/data && chown -R appuser:appuser /app
USER appuser

ENTRYPOINT ["python", "-m", "src.setup"]
