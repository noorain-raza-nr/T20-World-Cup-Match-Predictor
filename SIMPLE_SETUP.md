# T20 Cricket Predictor: Simple Setup Guide

## Quick Start (Windows)

```bash
# 1. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install all required packages
pip install streamlit pandas numpy scikit-learn xgboost plotly requests zipfile38 tqdm trafilatura pyyaml matplotlib seaborn

# 3. Start the application
streamlit run main.py
```

## Quick Start (macOS/Linux)

```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install all required packages
pip install streamlit pandas numpy scikit-learn xgboost plotly requests zipfile38 tqdm trafilatura pyyaml matplotlib seaborn

# 3. Start the application
streamlit run main.py
```

That's it! The application will open in your web browser automatically.

## Using Dependencies File (Alternative)

If you prefer using the dependencies file:

```bash
pip install -r dependencies.txt
```

## Main Features

- **Match Prediction**: Predict outcomes between any two T20 teams with 68.03% accuracy using XGBoost
- **Tournament Simulation**: Simulate entire tournaments with our Neural Network model (67% accuracy)
- **Player Analytics**: Analyze 823 international players with our Random Forest model (65% accuracy)
- **Team Statistics**: Comprehensive visualization of data from 1,170 T20 matches
- **Model Metrics**: Detailed metrics for all 6 machine learning models used in the application
- **All Models Overview**: Complete architecture diagrams and performance metrics for all models

### Machine Learning Models Used

| Model | Purpose | Primary Metrics | Data Points |
|-------|---------|-----------------|-------------|
| XGBoost Classifier | Match outcome prediction | Accuracy: 68.03%, AUC: 0.74 | 1,170 matches |
| Random Forest | Player performance analysis | Accuracy: 65%, OOB: 0.63 | 823 players |
| Linear Regression | Run projections | R²: 0.78-0.82, RMSE: 5.2-7.3 | 23,000+ overs |
| Neural Network | Tournament simulation | Accuracy: 67%, Params: 3,505 | 49 tournaments |
| KMeans | Player role clustering | Silhouette: 0.72, Clusters: 5 | 823 players |
| Bayesian Inference | Live win probability | Accuracy: 70%, AUC: 0.76 | 35,000+ balls |

All data is sourced from real T20 cricket matches from cricsheet.org, with 1,170 international matches processed through our ETL pipeline.