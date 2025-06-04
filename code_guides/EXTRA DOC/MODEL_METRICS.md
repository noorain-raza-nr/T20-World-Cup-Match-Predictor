# T20 Cricket Predictor: Model Metrics & Performance

This document provides detailed metrics and performance information for all six machine learning models used in the T20 Cricket Predictor platform.

## Summary of Models

| Model | Purpose | Primary Metrics | Data Points |
|-------|---------|-----------------|-------------|
| XGBoost Classifier | Match outcome prediction | Accuracy: 68.03%, AUC: 0.74 | 1,170 matches |
| Random Forest | Player performance analysis | Accuracy: 65%, OOB: 0.63 | 823 players |
| Linear Regression | Run projections | R²: 0.78-0.82, RMSE: 5.2-7.3 | 23,000+ overs |
| Neural Network | Tournament simulation | Accuracy: 67%, Params: 3,505 | 49 tournaments |
| KMeans | Player role clustering | Silhouette: 0.72, Clusters: 5 | 823 players |
| Bayesian Inference | Live win probability | Accuracy: 70%, AUC: 0.76 | 35,000+ balls |

## 1. XGBoost Classifier (Match Prediction)

### Purpose
Primary model for predicting match outcomes between any two T20 teams.

### Architecture
- **Model Type**: Gradient Boosted Decision Trees
- **Implementation**: XGBoost 2.0.1
- **Hyperparameters**:
  - Learning rate: 0.1
  - Max depth: 6
  - Number of estimators: 100
  - Subsample: 0.8
  - Colsample bytree: 0.8
  - Alpha: 0.0
  - Lambda: 1.0

### Performance Metrics
```
Accuracy: 0.6803
Precision: 0.71
Recall: 0.65
F1 Score: 0.68
AUC-ROC: 0.74
Log Loss: 0.58
```

### Cross-Validation
- **Validation Method**: 3-fold cross-validation
- **CV Scores**: [0.48974359, 0.75897436, 0.79230769]
- **Mean CV Score**: 0.6803 (±0.2709)

### Feature Importance
1. Head-to-head records: 26.33%
2. Recent form: 17.18%
3. Team strength: 12.77%
4. Home advantage: 6.50%
5. Batting average: 6.45%
6. Other features: 30.77%

## 2. Random Forest (Player Performance Analysis)

### Purpose
Analyzes and predicts individual player performance based on historical data.

### Architecture
- **Model Type**: Random Forest Ensemble
- **Implementation**: scikit-learn RandomForestClassifier
- **Hyperparameters**:
  - Estimators: 150
  - Max depth: 12
  - Min samples split: 5
  - Min samples leaf: 2
  - Bootstrap: True
  - Criterion: Gini

### Performance Metrics
```
Accuracy: 0.65
Precision: 0.68
Recall: 0.61
F1 Score: 0.64
OOB Score: 0.63
```

### Features
- Historical batting/bowling statistics
- Opposition team analysis
- Venue performance
- Recent form with exponential decay weighting
- Career progression trends

## 3. Linear Regression (Run Projections)

### Purpose
Predicts total innings scores and required run rates for ongoing matches.

### Architecture
- **Model Type**: Multivariate Linear Regression
- **Implementation**: scikit-learn LinearRegression
- **Regularization**: Ridge (alpha: 0.5)

### Performance Metrics
```
R² (First Innings): 0.78
R² (Second Innings): 0.82
RMSE (First Innings): 7.3
RMSE (Second Innings): 5.2
MAE: 4.1
MAPE: 14.5%
```

### Key Features
- Current run rate
- Wickets remaining
- Balls remaining
- Historical venue scoring patterns
- Team batting strength

## 4. Neural Network (Tournament Simulation)

### Purpose
Simulates complete tournament outcomes including group stages and knockouts.

### Architecture
- **Model Type**: Multi-layer Perceptron
- **Implementation**: scikit-learn MLPClassifier
- **Layer Configuration**:
  - Input: 24 nodes
  - Hidden 1: 64 nodes (ReLU)
  - Hidden 2: 32 nodes (ReLU)
  - Output: 2 nodes (Softmax)
- **Parameters**: 3,505 total

### Performance Metrics
```
Accuracy: 0.67
Validation Accuracy: 0.65
Loss: 0.48
Validation Loss: 0.51
```

### Features
- Team strength metrics
- Tournament format considerations
- Knockout stage pressure factors
- Group stage momentum

## 5. KMeans (Player Role Clustering)

### Purpose
Classifies players into specialized roles based on performance statistics.

### Architecture
- **Model Type**: K-Means Clustering
- **Implementation**: scikit-learn KMeans
- **Configuration**:
  - Clusters: 5
  - Init: k-means++
  - Algorithm: Elkan
  - Max iterations: 300

### Performance Metrics
```
Silhouette Score: 0.72
Inertia: 432.15
Iterations to Converge: 8
```

### Cluster Roles
1. **Pure Batsmen**: High batting, minimal bowling
2. **All-rounders**: Balanced batting and bowling
3. **Bowling All-rounders**: Moderate batting, strong bowling
4. **Pure Bowlers**: Minimal batting, high bowling
5. **Wicketkeeper-Batsmen**: High batting, keeping skills

## 6. Bayesian Inference (Live Win Probability)

### Purpose
Calculates ball-by-ball win probability updates during live matches.

### Architecture
- **Model Type**: Bayesian Inference with Dynamic Updates
- **Implementation**: Custom Bayesian model with conjugate priors
- **Prior Distribution**: Beta distribution calibrated on historical match data

### Performance Metrics
```
Accuracy: 0.70
AUC: 0.76
Calibration Error: 0.042
Log Loss: 0.53
```

### Update Factors
- Ball-by-ball events (runs, wickets)
- Required run rate changes
- Resources remaining (overs, wickets)
- Historical chasing performance
- Batting/bowling strength of remaining players

## Training Pipeline

All models follow a standardized training pipeline:

1. **Data Preparation**:
   - Match data collected from 1,170 international T20 matches
   - Feature extraction and engineering (17 primary features)
   - Missing value imputation
   - Outlier detection and handling

2. **Validation Approach**:
   - 80/20 train-test split for initial evaluation
   - Cross-validation for robust performance estimation
   - Temporal validation (training on past, testing on future matches)

3. **Hyperparameter Optimization**:
   - Grid search for optimal parameters
   - Bayesian optimization for neural network architecture

4. **Performance Evaluation**:
   - Comprehensive metrics suite
   - Feature importance analysis
   - Model explainability techniques

## Continuous Improvement Process

The model training and evaluation process includes:

1. **Regular Retraining**: Models are retrained quarterly with new match data
2. **A/B Testing**: New features and architectures are tested against baseline models
3. **Feature Evolution**: Feature importance is regularly assessed and updated
4. **Benchmarking**: Models are compared against external prediction systems
5. **Feedback Loop**: Prediction accuracy is incorporated into future training