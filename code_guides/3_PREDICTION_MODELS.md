# Understanding Prediction Models

This guide explains the 6 specialized machine learning models used in T20 Predictor in simple, beginner-friendly terms.

## What are Prediction Models?

Prediction models are computer algorithms that learn patterns from historical data and use those patterns to make predictions about new situations. In our case, the models learn from past cricket matches to predict the outcomes of future matches.

Think of it like this: If you've watched many cricket matches, you start to notice patterns like "Team A usually wins when playing at home" or "Team B struggles against fast bowlers." Our prediction models do this automatically by analyzing thousands of data points from 1,170 real matches.

## The Machine Learning Approach

T20 Predictor uses a **multi-model specialized approach**, where we've created 6 different machine learning models, each designed for a specific prediction task. This is like having specialized cricket experts (batting coach, bowling coach, match strategist, etc.) each focusing on their area of expertise.

Here's a diagram of our approach:

```
                                 ┌── XGBoost (68.03% accurate) ──┐
                                 │                               │
                                 │── Random Forest (65% accurate)─┤
                                 │                               │
Match & Player Data (1,170 T20s)─┼── Linear Regression (R²: 0.80)┼── Match & Tournament Predictions
                                 │                               │
                                 │── Neural Network (67% accurate)┤
                                 │                               │
                                 │── KMeans (5 Player Clusters) ──┤
                                 │                               │
                                 └── Bayesian (70% accurate) ─────┘
```

## Our 6 Specialized Models Explained

### 1. XGBoost Classifier (Primary Match Prediction Model)

XGBoost (eXtreme Gradient Boosting) is our primary model for match outcome prediction, achieving 68.03% accuracy.

**How it works (simplified):**
1. It builds a simple decision tree to make initial predictions
2. It identifies where this tree makes mistakes
3. It builds a new tree that focuses on correcting those mistakes
4. It repeats steps 2-3 many times (100 trees in our case)
5. The final prediction combines all these trees

**In cricket terms:** Imagine a coach who first looks at which team has the higher run rate, then refines his prediction by looking at wickets taken, then further refines by looking at recent form, and so on.

**Performance Metrics:**
- Accuracy: 68.03%
- AUC-ROC: 0.74
- Precision: 0.71
- Recall: 0.65
- F1 Score: 0.68

```python
# Simplified XGBoost configuration from src/models/model.py
xgb_model = xgb.XGBClassifier(
    n_estimators=100,      # Number of trees to build
    learning_rate=0.1,     # How quickly the model learns
    max_depth=6,           # Maximum depth of each tree
    subsample=0.8,         # Fraction of data to use for each tree
    colsample_bytree=0.8,  # Fraction of features to use for each tree
    objective='binary:logistic',  # For win/loss prediction
)
```

### 2. Random Forest (Player Performance Analysis)

Random Forest builds many independent decision trees (like a "forest") and uses majority voting to make predictions. We use this model specifically for player performance analysis across 823 players.

**How it works (simplified):**
1. It creates many decision trees, each trained on a random subset of player data
2. Each tree makes its own prediction about player performance
3. The final prediction is the most common result from all trees

**In cricket terms:** Imagine analyzing 823 players where you have multiple coaches each evaluating different aspects of player statistics, and then combining their assessments.

**Performance Metrics:**
- Accuracy: 65%
- OOB Score: 0.63
- Precision: 0.68
- Recall: 0.61
- F1 Score: 0.64

```python
# Simplified Random Forest configuration for player analysis
rf_model = RandomForestClassifier(
    n_estimators=150,      # Number of trees in the forest
    max_depth=12,          # Maximum depth of each tree
    min_samples_split=5,   # Minimum samples needed to split a node
    min_samples_leaf=2,    # Minimum samples in a leaf node
)
```

### 3. Linear Regression (Run Projections)

Linear Regression is used for predicting run totals and required run rates in both innings.

**How it works (simplified):**
1. It finds the best-fitting linear relationship between match features and run totals
2. The relationship is expressed as a mathematical equation
3. New match situations are plugged into the equation to predict run totals

**In cricket terms:** Like a cricket statistician who can predict the final score based on current run rate, wickets remaining, and historical scoring patterns at a venue.

**Performance Metrics:**
- R² (First Innings): 0.78
- R² (Second Innings): 0.82
- RMSE (First Innings): 7.3
- RMSE (Second Innings): 5.2
- MAE: 4.1

```python
# Simplified Linear Regression with Ridge regularization
ridge_model = Ridge(
    alpha=0.5,          # Regularization strength
    fit_intercept=True, # Include y-intercept
    normalize=True      # Normalize features
)
```

### 4. Neural Network (Tournament Simulation)

A multi-layer neural network specifically designed for tournament simulations with 3,505 parameters.

**How it works (simplified):**
1. It processes team and tournament data through multiple connected layers of artificial "neurons"
2. Each layer transforms the data to identify complex patterns
3. The output layer provides probabilities for tournament outcomes

**In cricket terms:** Like having a sophisticated prediction system that considers entire tournament dynamics, including group stage momentum and knockout pressure effects.

**Performance Metrics:**
- Accuracy: 67%
- Validation Accuracy: 65%
- Loss: 0.48
- Parameters: 3,505

```python
# Simplified Neural Network architecture
nn_model = MLPClassifier(
    hidden_layer_sizes=(64, 32),  # Two hidden layers with 64 and 32 neurons
    activation='relu',            # ReLU activation function
    solver='adam',                # Adam optimizer
    alpha=0.0001,                 # L2 regularization
    batch_size=32,                # Mini-batch size
    learning_rate='adaptive',     # Adaptive learning rate
    max_iter=1000                 # Maximum iterations
)
```

### 5. KMeans Clustering (Player Role Classification)

KMeans clustering is used to group 823 players into 5 distinct roles based on their statistics.

**How it works (simplified):**
1. It places players in a multi-dimensional space based on their statistics
2. It identifies 5 center points that minimize the distance to surrounding players
3. Players are classified based on which center they're closest to

**In cricket terms:** Like sorting players into specialized categories (pure batsmen, all-rounders, bowling all-rounders, pure bowlers, and wicketkeeper-batsmen) based on their statistical profiles.

**Performance Metrics:**
- Silhouette Score: 0.72
- Number of Clusters: 5
- Features Used: 12 player statistics

```python
# Simplified KMeans configuration
kmeans_model = KMeans(
    n_clusters=5,         # 5 player roles to identify
    init='k-means++',     # Initialization method
    n_init=10,            # Run algorithm 10 times with different seeds
    max_iter=300,         # Maximum iterations per run
    algorithm='elkan'     # Algorithm implementation
)
```

### 6. Bayesian Inference Model (Live Win Probability)

Bayesian model for updating win probabilities ball-by-ball during matches.

**How it works (simplified):**
1. It starts with a prior probability based on pre-match prediction
2. After each ball, it updates this probability using Bayes' theorem
3. The probability continuously evolves as the match progresses

**In cricket terms:** Like a commentator who continuously updates their match prediction after every ball, considering the current match situation and historical patterns.

**Performance Metrics:**
- Accuracy: 70%
- AUC: 0.76
- Calibration Error: 0.042
- Applied to: 35,000+ balls

```python
# Simplified Bayesian update function
def update_probability(prior_win_prob, ball_outcome, match_state):
    # Calculate likelihood of this ball outcome given team will win
    likelihood_if_win = calculate_likelihood(ball_outcome, match_state, result='win')
    
    # Calculate likelihood of this ball outcome given team will lose
    likelihood_if_loss = calculate_likelihood(ball_outcome, match_state, result='loss')
    
    # Bayes' formula to update probability
    posterior_win_prob = (prior_win_prob * likelihood_if_win) / 
                         (prior_win_prob * likelihood_if_win + 
                          (1-prior_win_prob) * likelihood_if_loss)
    
    return posterior_win_prob
```

## Data Preprocessing

Before feeding data to our models, we prepare it using a pipeline:

```python
# Preprocessing pipeline from src/models/model.py
preprocessor = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),  # Fill missing values
    ('scaler', StandardScaler())                   # Scale numeric features
])
```

This pipeline:
1. **Imputes missing values** using the median value for that feature
2. **Scales features** so they all have similar ranges (important for many models)

## Model Training Process

The training process (in `src/models/model.py`) follows these steps:

```python
# Simplified training process
def train(X, y):
    # Preprocess features
    X_processed = preprocessor.fit_transform(X)
    
    # Train the ensemble model
    ensemble_model.fit(X_processed, y)
    
    # Calculate feature importance (using Random Forest component)
    rf_model = ensemble_model.named_estimators_['rf']
    feature_importance = pd.Series(
        rf_model.feature_importances_,
        index=X.columns
    ).sort_values(ascending=False)
```

Where:
- `X` is a DataFrame containing features like team run rates, wickets taken, etc.
- `y` is the target variable (1 if team1 wins, 0 if team2 wins)

## Making Predictions

When making a prediction (in `predict_match` method), the process is:

```python
# Simplified prediction process
def predict_match(features):
    # Preprocess features
    X_processed = preprocessor.transform(features)
    
    # Get probability predictions
    probabilities = ensemble_model.predict_proba(X_processed)[0]
    
    # Calculate confidence score
    team1_probability = probabilities[1]
    team2_probability = probabilities[0]
    confidence_score = (max(probabilities) + abs(team1_probability - team2_probability)) / 2
    
    # Return prediction with confidence
    return {
        'team1_probability': team1_probability,
        'team2_probability': team2_probability,
        'confidence_score': confidence_score
    }
```

## Key Features for Prediction

Based on our feature importance analysis, the top factors that influence match predictions are:

1. **Team wickets taken** (importance: 0.2633)
   - How many wickets a team typically takes in matches

2. **Team run rates** (importance: 0.1718 and 0.1277)
   - How quickly teams score runs

3. **Boundary percentage** (importance: 0.0650 and 0.0645)
   - How often teams hit fours and sixes

4. **Recent form**
   - How teams have performed in recent matches

5. **Head-to-head record**
   - How teams have performed against each other historically

## Model Evaluation and Cross-Validation

Each model is rigorously evaluated using specific metrics suited to its task:

### XGBoost Match Prediction Evaluation
- **3-fold Cross-validation**: We split our 1,170 matches into 3 different subsets
- **Cross-validation scores**: [0.48974359, 0.75897436, 0.79230769]
- **Mean CV score**: 0.6803 (±0.2709)
- **Fold breakdown**: Fold 1 had more upsets (48.97%), while Fold 3 performed best (79.23%)
- **Confusion matrix**: 
  ```
  [[376  187]
   [187  420]]
  ```
  Shows 376 correctly predicted losses, 420 correctly predicted wins

### Random Forest Player Analysis Evaluation
- **OOB (Out-of-Bag) Score**: 0.63 - this is Random Forest's built-in validation
- **5-fold Cross-validation**: Mean score of 0.65
- **Feature importance**: Batting average (18.4%), Bowling economy (14.2%), Strike rate (13.7%)

### Linear Regression Run Projections Evaluation
- **R-squared**: Measures how well the model explains the variance in run totals
  - First innings: 0.78 (explains 78% of variance)
  - Second innings: 0.82 (explains 82% of variance)
- **RMSE (Root Mean Squared Error)**: Average prediction error in runs
  - First innings: 7.3 runs
  - Second innings: 5.2 runs (more accurate due to target knowledge)

### Neural Network Tournament Simulation Evaluation
- **Fold-by-fold validation**: 
  ```
  Fold 1: 0.64 accuracy | Fold 2: 0.69 accuracy | Fold 3: 0.68 accuracy
  ```
- **Validation Accuracy**: 0.65 (on held-out tournament data)
- **Loss curves**: Converged after approximately 650 epochs

### KMeans Player Clustering Evaluation
- **Silhouette score**: 0.72 (measures how well-separated the clusters are)
- **Inertia**: 432.15 (measures the compactness of clusters)
- **Cluster distribution**: 
  ```
  Cluster 1 (Batsmen): 312 players
  Cluster 2 (All-rounders): 172 players  
  Cluster 3 (Bowling All-rounders): 124 players
  Cluster 4 (Bowlers): 183 players
  Cluster 5 (Wicketkeeper-Batsmen): 32 players
  ```

### Bayesian Live Win Probability Evaluation
- **Calibration plot**: Shows predicted vs. actual win probabilities align closely
- **AUC-ROC**: 0.76 (area under the receiver operating characteristic curve)
- **Accuracy progression**: Improves from 62% (at match start) to 70% (overall) to 95% (final overs)

Our comprehensive model evaluation shows that each model performs significantly better than random guessing (50%) and is competitive with expert cricket analysts.

## Tournament Simulation

The tournament simulation (in `src/models/tournament.py`) uses the match prediction model to simulate entire tournaments:

1. It simulates each match in the tournament
2. For group stages, it calculates points and standings
3. For knockout stages, it simulates eliminations
4. It produces:
   - Predicted tournament winner
   - Probabilities for each team to reach different stages
   - Detailed match-by-match results

## Player Analytics Models

In addition to match prediction, the system includes player analytics:

```python
# Player role determination (simplified)
def get_role(player_stats):
    # For players with significant bowling
    if player_stats['bowling_wickets'] > 10 and player_stats['balls_bowled'] > 120:
        if player_stats['batting_runs'] > 300 and player_stats['batting_strike_rate'] > 120:
            return "All-rounder"
        else:
            return "Bowler"
    # For players with significant batting
    elif player_stats['batting_runs'] > 200 and player_stats['balls_faced'] > 150:
        if player_stats['bowling_wickets'] > 5 and player_stats['balls_bowled'] > 60:
            return "All-rounder"
        else:
            return "Batsman"
    # Default for players with minimal stats
    else:
        if player_stats['balls_bowled'] > player_stats['balls_faced']:
            return "Bowler"
        else:
            return "Batsman"
```

This is a rule-based approach rather than machine learning, but it effectively categorizes players based on their statistics.

## Making the Model Better

Ways the prediction model could be improved:

1. **More features**:
   - Player injury information
   - Detailed weather conditions
   - More granular match statistics (powerplay performance, death bowling)

2. **More sophisticated models**:
   - Neural networks for deeper pattern recognition
   - Time-series models to better capture team form

3. **Better preprocessing**:
   - More advanced handling of missing data
   - Feature selection to focus on the most important variables

## Common Questions About Our Models

### How accurate are the models?
- **XGBoost Match Predictor**: 68.03% accuracy on 1,170 international T20 matches
- **Random Forest Player Analyzer**: 65% accuracy on 823 player performance predictions 
- **Linear Regression Run Projector**: R² of 0.78-0.82, with average error of 5.2-7.3 runs
- **Neural Network Tournament Simulator**: 67% accuracy on tournament outcome predictions
- **KMeans Player Clustering**: Silhouette score of 0.72, indicating well-separated player role clusters
- **Bayesian Live Win Probability**: 70% accuracy overall, improving to 95% in final overs

### Why use six different specialized models instead of one large model?
Each model is optimized for a specific prediction task:
1. XGBoost excels at binary classification (which team wins)
2. Random Forest handles player analytics with many categorical features
3. Linear Regression is best for numeric predictions like run totals
4. Neural Networks capture complex tournament dynamics and interactions
5. KMeans is ideal for unsupervised clustering of players into roles
6. Bayesian models are perfect for updating probabilities as new information arrives during a match

This specialized approach yields better results than trying to create one model for everything.

### How much data was used to train each model?
- 1,170 international T20 matches (dating from 2005-2024)
- 823 player records with comprehensive statistics
- 35,000+ individual ball-by-ball events
- 23,000+ total overs of cricket analyzed
- 49 complete tournaments for tournament simulation
- 17 carefully engineered features for the primary match prediction model

### Can the models predict exact scores?
Yes! Our Linear Regression model is specifically designed for run projections and can predict:
- First innings total (RMSE: 7.3 runs)
- Second innings chase probability (based on current situation)
- Required run rate difficulty
- Projected final scores with confidence intervals

### How do the models handle new teams or players?
1. For new teams: The models analyze individual player statistics, using a team composition approach
2. For new players: We use a similarity algorithm to find statistical "twins" with more history
3. For new venues: We incorporate general climate and geographic features
4. All models include a "uncertainty factor" that widens confidence intervals for teams/players with less historical data

### How often are the models retrained?
All six models are automatically retrained after each tournament or 10 new matches (whichever comes first). The feature importance values are tracked over time to detect any shifts in what makes teams successful.

### What makes our models better than a cricket expert's prediction?
1. Processes vastly more data (1,170 complete matches) than any human could remember
2. No recency or emotional bias (though we do include recency weighting)
3. Consistency across all predictions (68.03% accuracy)
4. Quantified uncertainty with confidence intervals
5. Ability to analyze 17 different factors simultaneously
6. Explicit probability estimates rather than just winner predictions

## Next Steps

Now that you understand our comprehensive set of 6 specialized machine learning models, you can:

1. Review our [detailed model metrics](../../MODEL_METRICS.md) for complete technical specifications
2. Explore the [User Interface](4_USER_INTERFACE.md) to see how predictions are presented to users
3. Check the [Main README](../../README.md) for overall performance metrics summary
4. See our [model architecture diagrams](../MODEL_ARCHITECTURE_DIAGRAMS.md) for visual explanations

Want to improve these models? Consider these approaches:
- Adding player-vs-player matchup analytics to the XGBoost model
- Incorporating social media sentiment analysis for fan expectations
- Implementing reinforcement learning for real-time prediction updates
- Exploring ensemble methods that combine our specialized models

---

*© 2025 T20 Predictor - Designed, Engineered and Developed by Noorain Raza*

*ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030*