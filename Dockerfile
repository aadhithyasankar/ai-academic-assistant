"""
Docker configuration for deployment
"""

FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create directories
RUN mkdir -p uploads data

# Expose port
EXPOSE 5000

# Set environment
ENV FLASK_APP=backend/app.py
ENV FLASK_ENV=production

# Run application
CMD ["python", "run.py"]
