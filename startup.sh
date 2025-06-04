#!/bin/bash

# Create necessary directories
mkdir -p data/cricket_data/processed
mkdir -p data/cricket_data/raw
mkdir -p .streamlit

# Get the port from environment or use default
PORT=${PORT:-10000}

# Set up Streamlit configuration
echo "[server]
headless = true
address = \"0.0.0.0\"
port = $PORT
enableCORS = false
enableXsrfProtection = false
maxUploadSize = 200

[browser]
gatherUsageStats = false

[theme]
primaryColor = \"#FF6B6B\"
backgroundColor = \"#FFFFFF\"
secondaryBackgroundColor = \"#F0F2F6\"
textColor = \"#262730\"
" > .streamlit/config.toml

# Make startup script executable
chmod +x startup.sh

# Initialize data if needed (optional - will use cached data if available)
echo "Setting up T20 Cricket Predictor..."

# Start the application
echo "Starting T20 Cricket Predictor on port $PORT..."
streamlit run main.py --server.port $PORT --server.address 0.0.0.0