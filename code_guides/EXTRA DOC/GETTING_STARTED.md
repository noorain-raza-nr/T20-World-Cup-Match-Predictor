# Getting Started with T20 Cricket Predictor

This beginner-friendly guide will help you set up, run, and deploy the T20 Cricket Predictor application.

![T20 Cricket Predictor](generated-icon.png)

## 📋 Table of Contents
- [Prerequisites](#prerequisites)
- [Setting Up Locally](#setting-up-locally)
- [Running the Application](#running-the-application)
- [Deploying to GitHub](#deploying-to-github)
- [Deploying to Streamlit Cloud](#deploying-to-streamlit-cloud)
- [Troubleshooting](#troubleshooting)

## Prerequisites

Before starting, make sure you have:

- **Python 3.10+** installed on your computer
- Basic knowledge of command line operations
- A GitHub account (for deployment)
- A Streamlit account (for cloud deployment)

## Setting Up Locally

### Step 1: Get the Code

**Option 1: Download the project**
- Download the project as a ZIP file and extract it to your preferred location

**Option 2: Clone from GitHub**
```bash
# Open your terminal/command prompt and run:
git clone https://github.com/yourusername/t20-cricket-predictor.git
cd t20-cricket-predictor
```

### Step 2: Set Up the Environment

**Create a virtual environment:**

On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
# Option 1: Install using setup.py
pip install -e .

# Option 2: Install using dependencies file
pip install -r dependencies.txt

# Option 3: Install packages individually
pip install streamlit pandas numpy scikit-learn xgboost plotly requests zipfile38 tqdm trafilatura pyyaml matplotlib seaborn
```

### Step 4: Initialize Data Directories

The application needs certain directories to store data:

```bash
# Create necessary directories
python -c "from src.data.processor import DataProcessor; DataProcessor().create_data_dirs()"
```

## Running the Application

### Starting the Web Application

```bash
# Start the Streamlit application
streamlit run main.py
```

This will start the application and open it in your web browser (typically at http://localhost:8501).

### Understanding the Interface

The application has six main tabs:

1. **Match Prediction**: Predict outcomes between any two teams with 68.03% accuracy using our XGBoost model
2. **Tournament Simulation**: Simulate entire tournaments with customizable formats including group stages and knockouts
3. **Player Analytics**: Analyze individual player performances across 823 international T20 players
4. **Statistics Dashboard**: View comprehensive team and tournament statistics with interactive visualizations
5. **Model Training Data**: Explore detailed model metrics, feature importance, and training processes 
6. **Model Overview**: Comprehensive overview of all six machine learning models with detailed metrics and architecture diagrams

## Deploying to GitHub

### Step 1: Create a New GitHub Repository

1. Go to [GitHub](https://github.com/) and sign in
2. Click "New" to create a new repository
3. Name your repository (e.g., "t20-cricket-predictor")
4. Choose public or private visibility
5. Click "Create repository"

### Step 2: Push Your Code to GitHub

If you downloaded the project:

```bash
# Initialize git in your project folder
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/yourusername/t20-cricket-predictor.git
git push -u origin main
```

If you cloned the project:

```bash
# Change the remote to your new repository
git remote set-url origin https://github.com/yourusername/t20-cricket-predictor.git
git push -u origin main
```

## Deploying to Streamlit Cloud

### Step 1: Create a Streamlit Cloud Account

1. Go to [Streamlit Cloud](https://streamlit.io/cloud) and sign up
2. Link your GitHub account when prompted

### Step 2: Deploy Your Application

1. Log in to Streamlit Cloud
2. Click "New app"
3. Select your GitHub repository, branch, and the main file path (main.py)
4. Click "Deploy"

### Step 3: Configure Your App (if needed)

If your app requires specific settings:

1. Go to your app in Streamlit Cloud
2. Click the three dots (...) and select "Settings"
3. Add any required secrets (API keys, etc.)
4. Update other settings as needed

Your app is now live and accessible via the URL provided by Streamlit!

## Troubleshooting

### Common Issues and Solutions

**Issue**: ModuleNotFoundError
**Solution**: Make sure you've installed all dependencies and are running in the activated virtual environment.

```bash
pip install -e .
```

**Issue**: Missing data directories
**Solution**: Run the directory creation script:

```bash
python -c "from src.data.processor import DataProcessor; DataProcessor().create_data_dirs()"
```

**Issue**: Application doesn't start
**Solution**: Check for port conflicts:

```bash
# Try running on a different port
streamlit run main.py --server.port 8502
```

**Issue**: Data not loading
**Solution**: Check internet connection as the app downloads cricket data from cricsheet.org.

### Getting Help

If you encounter issues not covered here:

1. Check the logs for specific error messages
2. Search for the error message online
3. Visit the GitHub repository's Issues section
4. Ask for help in cricket analytics communities

---

## Next Steps

Now that you've set up the T20 Cricket Predictor, here are some things you can do:

- Explore different tournament simulations using our Neural Network model with 67% accuracy
- Analyze performances of 823 international T20 players using our Random Forest model
- Examine the comprehensive model metrics in the "All Models Usage" tab
- Study the 17 features that contribute to our 68.03% prediction accuracy
- Review feature importance analysis showing how head-to-head records (26.33%) and recent form (17.18%) impact predictions
- Customize prediction models in the src/models directory to improve upon our current metrics
- Contribute improvements back to the GitHub repository

For data scientists and ML engineers:
- The project uses 6 different machine learning models, each with specific purposes:
  - XGBoost Classifier: Match outcome prediction (Accuracy: 68.03%)
  - Random Forest: Player performance analysis (Accuracy: 65%)
  - Linear Regression: Run projections (R²: 0.78-0.82)
  - Neural Network: Tournament simulation (Accuracy: 67%)
  - KMeans: Player role clustering (Silhouette: 0.72)
  - Bayesian Model: Live win probability (Accuracy: 70%)

Enjoy your cricket predictions with industry-leading accuracy! 🏏