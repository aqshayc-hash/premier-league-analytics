FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast package installation
RUN pip install uv

# Copy project files
COPY pyproject.toml .
COPY src/ src/
COPY dbt/ dbt/
COPY dagster.yaml .
COPY workspace.yaml .

# Install dependencies
RUN uv pip install --system ".[dashboard]"

# Set PYTHONPATH so pl_analytics is importable
ENV PYTHONPATH=/app/src

EXPOSE 3000 8501
