# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY render_requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r render_requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p data/cricket_data/processed data/cricket_data/raw .streamlit

# Make startup script executable
RUN chmod +x startup.sh

# Expose port
EXPOSE 10000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:10000/_stcore/health || exit 1

# Run the application
CMD ["./startup.sh"]