# T20 Predictor: Complete Code Structure Explained

This guide provides a beginner-friendly explanation of the entire codebase, file by file, to help you understand how the T20 Predictor system works.

## Project Structure Overview

```
├── main.py                        # Main application entry point
├── update_cricket_data.py         # Script to update cricket data
├── fetch_player_data.py           # Script to extract player statistics
├── update_data.sh                 # Shell script to automate data updates
├── examine_match.py               # Utility to examine match details
├── extract_player_data.py         # Script to extract player statistics
├── run_tests.py                   # Script to run all tests with coverage
├── dependencies.txt               # List of required packages
├── PROJECT_OVERVIEW.md            # Project overview documentation
├── TECHNICAL_STACK.md             # Technical details documentation
├── README.md                      # Project readme file
├── data/                          # Data directory
│   └── cricket_data/              # Cricket data directory
│       ├── raw/                   # Raw data from cricsheet.org
│       ├── processed/             # Processed match and player data
│       └── *.json                 # Individual match JSON files
├── src/                           # Source code directory
│   ├── __init__.py                # Package initializer
│   ├── data/                      # Data processing modules
│   │   ├── __init__.py            # Package initializer
│   │   ├── downloader.py          # Data download functionality
│   │   └── processor.py           # Data processing functionality
│   ├── models/                    # Machine learning models
│   │   ├── __init__.py            # Package initializer
│   │   ├── evaluation.py          # Model evaluation functionality
│   │   ├── model.py               # Core prediction model
│   │   ├── player_analytics.py    # Player analysis functionality
│   │   ├── predictor.py           # Match prediction functionality
│   │   └── tournament.py          # Tournament simulation functionality
│   ├── ui/                        # User interface components
│   │   └── __init__.py            # Package initializer
│   └── utils/                     # Utility functions
│       └── __init__.py            # Package initializer
└── tests/                         # Test directory
    ├── __init__.py                # Package initializer
    ├── test_data_processor.py     # Tests for data processor
    └── test_predictor.py          # Tests for match predictor
```

## Core Files Explained

### 1. Main Application File

**`main.py`**
- **Purpose**: This is the main entry point of the application that creates the Streamlit user interface.
- **What it does**: 
  - Sets up the Streamlit dashboard layout
  - Creates different pages/tabs for match prediction, player analysis, tournament simulation
  - Loads processed data and initializes prediction models
  - Handles user interactions and displays results
- **Key functions**:
  - The main sections are organized as different app pages/tabs
  - Input forms collect user selections (teams, players, etc.)
  - Visualizations display prediction results and statistics

### 2. Data Management Files

**`update_cricket_data.py`**
- **Purpose**: Updates the cricket match data from cricsheet.org
- **What it does**:
  - Downloads the latest T20 match data as ZIP files
  - Extracts match JSON files
  - Processes them into structured data
  - Saves processed data to CSV files
- **When to use**: Run this whenever you want to update the system with the latest cricket matches

**`fetch_player_data.py`**
- **Purpose**: Extracts and processes player statistics from match data
- **What it does**:
  - Analyzes all match files to extract player performance metrics
  - Calculates batting and bowling statistics
  - Determines player roles (batsman, bowler, all-rounder)
  - Creates a comprehensive player database
- **Key components**:
  - `CricketPlayerDataFetcher` class handles the entire process
  - Player role determination uses statistical thresholds

**`update_data.sh`**
- **Purpose**: Shell script to automate data update process
- **What it does**: Runs both data update scripts in sequence

**`extract_player_data.py`**
- **Purpose**: Specialized script for extracting player statistics
- **What it does**: Similar to fetch_player_data.py but with focus on detailed extraction

**`examine_match.py`**
- **Purpose**: Utility to examine individual match details
- **What it does**: Helps debug and analyze specific match data

### 3. Source Code Structure

#### Data Package (`src/data/`)

**`downloader.py`**
- **Purpose**: Handles downloading and extracting cricket data
- **What it does**:
  - Downloads data from cricsheet.org
  - Extracts ZIP files
  - Organizes raw data files
- **Key class**: `CricketDataDownloader` manages the download process

**`processor.py`**
- **Purpose**: Processes raw cricket data into usable formats
- **What it does**:
  - Reads JSON match files
  - Extracts features and statistics
  - Handles data cleaning and normalization
  - Creates structured DataFrames for analysis
- **Key class**: `DataProcessor` contains methods for various processing steps
- **Key methods**:
  - `process_all_matches()`: Processes all match files
  - `_calculate_runs()`, `_calculate_wickets()`: Extract match statistics
  - `_encode_categorical_features()`: Prepare data for machine learning

#### Models Package (`src/models/`)

**`model.py`**
- **Purpose**: Core machine learning model implementation
- **What it does**:
  - Defines the ensemble model architecture
  - Handles model training and prediction
  - Calculates feature importance
- **Key class**: `CricketPredictor` implements the prediction model
- **Key methods**:
  - `train()`: Trains the model with match data
  - `predict_match()`: Makes predictions with confidence scores
  - `get_feature_importance()`: Returns important prediction factors

**`predictor.py`**
- **Purpose**: Match prediction interface
- **What it does**:
  - Provides user-friendly prediction methods
  - Handles team-vs-team analysis
  - Supports live match prediction
- **Key class**: `MatchPredictor` offers prediction functionality
- **Key methods**:
  - `predict_match()`: Team vs team prediction
  - `predict_live_match()`: In-play prediction
  - `get_head_to_head_analysis()`: Historical matchup analysis

**`evaluation.py`**
- **Purpose**: Model evaluation and selection
- **What it does**:
  - Tests different model configurations
  - Evaluates prediction accuracy
  - Performs hyperparameter tuning
- **Key class**: `ModelEvaluator` manages evaluation process

**`player_analytics.py`**
- **Purpose**: Player performance analysis
- **What it does**:
  - Analyzes individual player statistics
  - Identifies top players by various metrics
  - Predicts player performance
- **Key class**: `PlayerAnalytics` provides player insights
- **Key methods**:
  - `get_top_players()`: Ranks players by metrics
  - `predict_player_performance()`: Forecasts player stats
  - `get_player_impact_score()`: Measures player contribution

**`tournament.py`**
- **Purpose**: Tournament simulation
- **What it does**:
  - Simulates entire tournaments (World Cup, league formats)
  - Predicts tournament standings
  - Calculates tournament win probabilities
- **Key class**: `TournamentSimulator` handles simulation
- **Key methods**:
  - `simulate_group_stage()`: Simulates group matches
  - `simulate_knockout_stage()`: Simulates finals stages
  - `get_tournament_winner()`: Predicts overall winner

#### Utils Package (`src/utils/`)
- Contains utility functions used across the project
- Includes helper methods for data manipulation, formatting, etc.

### 4. Testing Structure

**`run_tests.py`**
- **Purpose**: Runs all tests with coverage reporting
- **What it does**: Executes test suite and generates test coverage metrics

**`tests/test_data_processor.py`**
- **Purpose**: Tests for the data processor module
- **What it tests**: Ensures data processing works correctly

**`tests/test_predictor.py`**
- **Purpose**: Tests for the match predictor module
- **What it tests**: Verifies prediction functionality

### 5. Data Directory Structure

**`data/cricket_data/`**
- **Raw data** (`raw/`): Original JSON files from cricsheet.org
- **Processed data** (`processed/`): Cleaned and structured CSV files
  - `matches.csv`: Processed match data
  - `player_performances.csv`: Player statistics

## Data Flow Through the System

1. **Data Acquisition**:
   - `update_cricket_data.py` downloads match data
   - Raw JSON files are saved to `data/cricket_data/`

2. **Data Processing**:
   - `src/data/processor.py` processes match files
   - `fetch_player_data.py` extracts player statistics
   - Processed files are saved to `data/cricket_data/processed/`

3. **Model Training**:
   - `src/models/model.py` loads processed data
   - Models are trained on historical matches
   - Feature importance is calculated

4. **Prediction Generation**:
   - `src/models/predictor.py` uses trained models
   - User inputs from `main.py` provide match scenarios
   - Predictions with confidence scores are generated

5. **Visualization & Results**:
   - `main.py` displays predictions and insights
   - Interactive visualizations show analysis results

## How to Add New Features

If you want to extend the project, here are the key places to look:

1. **Add new prediction types**:
   - Extend the `predictor.py` file with new prediction methods
   - Update the UI in `main.py` to expose new functionality

2. **Add more data sources**:
   - Create new data downloaders in `src/data/`
   - Update the processing pipeline to handle new data formats

3. **Improve models**:
   - Modify the ensemble model in `model.py`
   - Add new features in the data processor

4. **Enhance the UI**:
   - Add new sections to `main.py`
   - Create additional visualizations

## Learning Path for Beginners

1. Start by understanding the data flow:
   - Look at match JSON files to understand cricket data structure
   - Follow how data is processed in `processor.py`

2. Then explore the prediction models:
   - Examine how features are selected in `model.py`
   - Study how predictions are generated in `predictor.py`

3. Finally, understand the user interface:
   - Explore the Streamlit components in `main.py`
   - See how predictions are presented to users

## Troubleshooting Common Issues

1. **Missing data files**:
   - Run `update_cricket_data.py` to download fresh data

2. **Model not training properly**:
   - Check the processed data files for integrity
   - Look at logs for feature extraction errors

3. **UI not displaying correctly**:
   - Ensure Streamlit is installed and configured
   - Check for errors in the console logs

4. **Poor prediction accuracy**:
   - Review feature importance to see what's driving predictions
   - Consider adding more recent match data

## Conclusion

The T20 Predictor system is designed in a modular way, making it easy to understand each component separately. The data flows logically from raw match files through processing, into models, and finally to the user interface. By understanding this structure, you can more easily navigate, use, and extend the codebase.

---

*© 2025 T20 Predictor - Designed, Engineered and Developed by Noorain Raza*

*ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030*