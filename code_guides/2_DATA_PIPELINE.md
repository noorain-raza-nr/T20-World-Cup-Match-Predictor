# Understanding the Data Pipeline

This guide explains how cricket data flows through the T20 Predictor system in simple terms.

## What is a Data Pipeline?

Think of a data pipeline like a factory assembly line. Raw materials (cricket match data) enter at one end, go through various processing stages, and come out as finished products (structured data ready for analysis and prediction) at the other end.

## T20 Predictor Data Pipeline Overview

```
Raw Cricket Data → Download → Process → Feature Engineering → Storage → Use for Prediction
```

## Step 1: Data Source

All cricket data comes from [cricsheet.org](https://cricsheet.org), which provides detailed ball-by-ball data for T20 matches in JSON format.

**Example of Raw Data:**
```json
{
  "meta": {
    "data_version": "1.1.0",
    "created": "2020-05-01",
    "revision": 1
  },
  "info": {
    "balls_per_over": 6,
    "city": "Mumbai",
    "dates": ["2019-05-07"],
    "event": {"name": "Indian Premier League 2019"},
    "gender": "male",
    "match_type": "T20",
    "officials": {
      "match_referees": ["M Nayyar"],
      "reserve_umpires": ["K Srinath"],
      "tv_umpires": ["Nand Kishore"],
      "umpires": ["C Shamshuddin", "S Ravi"]
    },
    "outcome": {
      "winner": "Mumbai Indians",
      "by": {"wickets": 6}
    },
    "overs": 20,
    "player_of_match": ["SL Malinga"],
    "players": {
      "Chennai Super Kings": [
        "SR Watson", "F du Plessis", "SK Raina", "AT Rayudu", 
        "MS Dhoni", "DJ Bravo", "RA Jadeja", "Harbhajan Singh", 
        "DL Chahar", "SN Thakur", "Imran Tahir"
      ],
      "Mumbai Indians": [
        "Q de Kock", "RG Sharma", "SA Yadav", "KA Pollard", 
        "HH Pandya", "KH Pandya", "JP Duminy", "RD Chahar", 
        "MJ McClenaghan", "JJ Bumrah", "SL Malinga"
      ]
    },
    "registry": {
      "people": {
        "AT Rayudu": "70d205f8",
        "C Shamshuddin": "4f23831d",
        "DJ Bravo": "87e562a9"
        // ... more player IDs
      }
    },
    "season": "2019",
    "team_type": "club",
    "teams": ["Chennai Super Kings", "Mumbai Indians"],
    "toss": {
      "decision": "field",
      "winner": "Mumbai Indians"
    },
    "venue": "MA Chidambaram Stadium"
  },
  "innings": [
    {
      "team": "Chennai Super Kings",
      "overs": [
        {
          "over": 0,
          "deliveries": [
            {
              "batter": "SR Watson",
              "bowler": "MJ McClenaghan",
              "non_striker": "F du Plessis",
              "runs": {"batter": 0, "extras": 0, "total": 0}
            },
            // ... more deliveries
          ]
        },
        // ... more overs
      ]
    },
    // Second innings
  ]
}
```

## Step 2: Data Download

The file `update_cricket_data.py` handles downloading this data:

```python
# Simplified version of what happens in update_cricket_data.py
import requests
import zipfile
import os

# Download ZIP file from cricsheet.org
url = "https://cricsheet.org/downloads/t20s_json.zip"
response = requests.get(url)

# Save and extract the ZIP file
with open("cricket_data.zip", "wb") as f:
    f.write(response.content)
    
with zipfile.ZipFile("cricket_data.zip", "r") as zip_ref:
    zip_ref.extractall("data/cricket_data/raw")
```

## Step 3: Data Processing

The `src/data/processor.py` file contains the `DataProcessor` class, which:
1. Reads each JSON match file
2. Extracts important information
3. Cleans and standardizes the data

**Key Processing Steps:**

```python
# Simplified version of what happens in processor.py
import json
import pandas as pd

# Load a match file
with open("match_file.json", "r") as f:
    match_data = json.load(f)

# Extract basic match information
match_info = {
    "match_id": match_data["info"]["registry"]["id"],
    "date": match_data["info"]["dates"][0],
    "venue": match_data["info"]["venue"],
    "team1": match_data["info"]["teams"][0],
    "team2": match_data["info"]["teams"][1],
    "winner": match_data["info"]["outcome"].get("winner", "No result")
}

# Extract innings data (simplified)
for innings in match_data["innings"]:
    team = innings["team"]
    runs = 0
    wickets = 0
    
    # Count runs and wickets
    for over in innings["overs"]:
        for delivery in over["deliveries"]:
            runs += delivery["runs"]["total"]
            if "wicket" in delivery:
                wickets += 1
                
    # Add to match information
    if team == match_info["team1"]:
        match_info["team1_runs"] = runs
        match_info["team1_wickets"] = wickets
    else:
        match_info["team2_runs"] = runs
        match_info["team2_wickets"] = wickets
```

## Step 4: Feature Engineering

Feature engineering means creating new data points that help with predictions. This happens in both the processor and predictor classes:

```python
# Simplified version of feature engineering
# Calculate run rates
match_info["team1_run_rate"] = match_info["team1_runs"] / 20  # 20 overs in T20
match_info["team2_run_rate"] = match_info["team2_runs"] / 20

# Calculate boundary percentage
match_info["team1_boundary_percentage"] = team1_boundaries / team1_balls * 100
match_info["team2_boundary_percentage"] = team2_boundaries / team2_balls * 100

# Calculate recent form (simplified)
match_info["team1_recent_form"] = team1_wins_last_5_matches / 5
match_info["team2_recent_form"] = team2_wins_last_5_matches / 5
```

## Step 5: Data Storage

The processed data is saved to CSV files for easy access:

- `data/cricket_data/processed/matches.csv`: Contains all processed match data
- `data/cricket_data/processed/player_performances.csv`: Contains player statistics

Example of processed data in `matches.csv`:
```
match_id,date,venue,team1,team2,winner,team1_runs,team1_wickets,team2_runs,team2_wickets,team1_run_rate,team2_run_rate,...
1001349,2019-05-07,Mumbai,Chennai Super Kings,Mumbai Indians,Mumbai Indians,149,8,157,3,7.45,7.85,...
```

## Step 6: Data for Prediction

When making predictions, the system:

1. Loads the processed data
2. Selects relevant features for the teams being compared
3. Feeds these features into the machine learning model

```python
# Simplified version of data preparation for prediction
def prepare_features(team1, team2):
    # Load processed match data
    matches_df = pd.read_csv("data/cricket_data/processed/matches.csv")
    
    # Get team statistics (simplified)
    team1_stats = calculate_team_stats(matches_df, team1)
    team2_stats = calculate_team_stats(matches_df, team2)
    
    # Create feature vector for prediction
    features = {
        "team1_run_rate": team1_stats["avg_run_rate"],
        "team1_wickets_rate": team1_stats["avg_wickets_per_match"],
        "team2_run_rate": team2_stats["avg_run_rate"],
        "team2_wickets_rate": team2_stats["avg_wickets_per_match"],
        # ... more features
    }
    
    return features
```

## Player Data Pipeline

In addition to match data, the system also processes player data:

1. `fetch_player_data.py` extracts individual player performances from match data
2. For each player, it calculates statistics like:
   - Batting average
   - Bowling average
   - Strike rate
   - Economy rate
3. It determines player roles (batsman, bowler, all-rounder)
4. The processed player data is stored in `player_performances.csv`

Example of player data:
```
player,team,role,matches_played,batting_runs,batting_average,batting_strike_rate,bowling_wickets,bowling_economy,bowling_average
V Kohli,India,Batsman,84,3159,52.65,138.24,0,0,0
JJ Bumrah,India,Bowler,57,26,4.33,80.14,67,6.62,21.45
```

## Data Update Process

The data pipeline is designed to be periodically updated:

1. Running `update_cricket_data.py` downloads the latest matches
2. New matches are automatically processed and added to the existing data
3. Models can be retrained with updated data using the same pipeline

## Benefits of This Pipeline

1. **Automation**: Once set up, data flows automatically from source to prediction
2. **Consistency**: Data is processed the same way every time
3. **Flexibility**: New data sources or features can be added easily
4. **Transparency**: Each step is documented and can be examined

## Common Questions

### How often is the data updated?
The data is updated manually by running the update scripts, but can be set up to run automatically.

### What happens with missing data?
The pipeline includes methods to handle missing values, using techniques like median imputation.

### Can I add my own data sources?
Yes! You would need to:
1. Create a new downloader module
2. Modify the processor to handle your data format
3. Update the feature engineering to include your new data

## Next Steps

Now that you understand how data flows through the system, learn about:

- [Prediction Models](3_PREDICTION_MODELS.md) to see how this data is used for predictions
- [User Interface](4_USER_INTERFACE.md) to understand how users interact with the system

---

*© 2025 T20 Predictor - Designed, Engineered and Developed by Noorain Raza*

*ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030*