# Getting Started with T20 Predictor

This guide will help you understand the basics of the T20 Predictor project and how to get started with it.

## What is T20 Predictor?

T20 Predictor is a cricket prediction and analytics platform that helps predict the outcomes of T20 cricket matches and provides insights about players and teams. It uses real cricket data and machine learning to make predictions.

## Project Structure Simplified

Here's what each main part of the project does:

```
├── main.py                  # The main application file that runs the user interface
├── update_cricket_data.py   # Script to update cricket data from cricsheet.org
├── fetch_player_data.py     # Script to get player statistics
├── data/                    # Folder containing all the cricket data
└── src/                     # Source code organized in folders
    ├── data/                # Code for downloading and processing data
    ├── models/              # Prediction models and algorithms
    └── utils/               # Helper functions used across the project
```

## How to Run the Project

1. Make sure you have all the required packages installed (listed in `dependencies.txt`)
2. Run the main application:
   ```
   streamlit run main.py
   ```
3. To update the cricket data:
   ```
   python update_cricket_data.py
   ```

## Key Components Explained Simply

### Data Collection

The project collects real cricket match data from [cricsheet.org](https://cricsheet.org), which provides ball-by-ball data for cricket matches in an easy-to-use format.

### Data Processing

The raw cricket data is processed to extract useful information like:
- Team performance statistics
- Player statistics
- Match outcomes

### Prediction Model

The project uses machine learning models to predict match outcomes:
- It analyzes patterns from past matches
- It considers team strengths and weaknesses
- It evaluates player performances

### User Interface

The project has a web interface (built with Streamlit) that allows users to:
- Predict match outcomes
- Analyze teams and players
- Simulate tournaments
- View performance statistics

## Next Steps

If you're new to the project, we recommend exploring these guides next:
- [Understanding the Data Pipeline](2_DATA_PIPELINE.md)
- [Exploring the Prediction Models](3_PREDICTION_MODELS.md)
- [User Interface Walkthrough](4_USER_INTERFACE.md)

## For Absolute Beginners

If you're new to programming or cricket analytics, don't worry! Here are some terms that might help:

- **T20**: A format of cricket where each team faces 20 overs (120 balls)
- **JSON**: A file format used to store structured data
- **DataFrame**: A table-like data structure used to organize cricket statistics
- **Machine Learning**: Computer algorithms that learn patterns from data
- **Streamlit**: A Python library that makes it easy to create web applications

Remember, the goal of this project is to make cricket predictions more accessible and understandable, even if you're not a cricket expert or a programmer!