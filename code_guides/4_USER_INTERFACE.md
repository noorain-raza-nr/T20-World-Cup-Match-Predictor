# User Interface Guide

This guide explains how the T20 Predictor user interface works in simple, beginner-friendly terms.

## What is Streamlit?

T20 Predictor uses a Python library called Streamlit to create its user interface. Streamlit makes it easy to turn data scripts into shareable web apps. Think of it as a way to build interactive websites using only Python.

## Main UI Structure

The application interface is organized into several sections using Streamlit's tab system:

```
T20 Predictor
├── Home
├── Match Predictor
├── Tournament Simulator
├── Player Analytics
├── Live Match Predictor
└── Team Analytics
```

Let's explore each section:

## Home Page

The home page is the main landing screen of the application, providing:

- Introduction to the T20 Predictor system
- Summary of recent cricket updates
- Navigation to other sections
- Quick insights based on recent matches

```python
# Simplified example of the home page code
import streamlit as st

st.title("T20 Cricket Predictor")
st.write("Welcome to the advanced T20 cricket prediction and analytics platform!")

st.markdown("""
### Key Features
- Match outcome prediction with confidence scores
- Tournament simulation
- Player performance analytics
- Live match win probability calculation
""")

# Latest cricket insights
st.subheader("Latest Cricket Insights")
st.write("Based on recent matches, bowlers taking early wickets in the powerplay have been the most influential factor in match outcomes.")
```

## Match Predictor

This section allows users to predict the outcome of a match between two teams:

```python
# Simplified match predictor UI code
def show_match_predictor():
    st.header("Match Predictor")
    
    # Team selection
    col1, col2 = st.columns(2)
    with col1:
        team1 = st.selectbox("Select Team 1", teams_list)
    with col2:
        team2 = st.selectbox("Select Team 2", teams_list)
    
    # Venue selection
    venue = st.selectbox("Select Venue (Optional)", ["Neutral Venue"] + venues_list)
    
    # Predict button
    if st.button("Predict Match Outcome"):
        # Get prediction from model
        prediction = predictor.predict_match(team1, team2, venue)
        
        # Display results
        st.subheader("Prediction Results")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Team 1 Win Probability", f"{prediction['team1_probability']*100:.1f}%")
        with col2:
            st.metric("Team 2 Win Probability", f"{prediction['team2_probability']*100:.1f}%")
        
        # Confidence gauge
        st.subheader("Prediction Confidence")
        create_gauge_chart(prediction['confidence_score'])
        
        # Key factors
        st.subheader("Key Factors")
        for factor, importance in prediction['feature_importance'].items()[:5]:
            st.write(f"- {factor}: {importance:.2f}")
```

Key UI components:
1. **Team Selection Dropdowns**: Let users select two teams
2. **Venue Selection**: Optional venue information
3. **Predict Button**: Triggers the prediction
4. **Results Display**:
   - Win probability for each team
   - Confidence gauge showing prediction reliability
   - Key factors influencing the prediction

## Tournament Simulator

This section allows users to simulate entire tournaments:

```python
# Simplified tournament simulator UI code
def show_tournament_simulator():
    st.header("Tournament Simulator")
    
    # Tournament format selection
    format_options = ["World Cup", "IPL", "Champions Trophy", "Custom"]
    tournament_format = st.selectbox("Select Tournament Format", format_options)
    
    if tournament_format == "World Cup":
        # Group settings for World Cup
        st.subheader("Group Stage")
        col1, col2 = st.columns(2)
        with col1:
            st.write("Group A")
            group_a_teams = st.multiselect("Select Group A Teams", teams_list, default=["India", "Australia", "England", "South Africa"])
        with col2:
            st.write("Group B")
            group_b_teams = st.multiselect("Select Group B Teams", teams_list, default=["Pakistan", "New Zealand", "West Indies", "Sri Lanka"])
    
    # Simulate button
    if st.button("Simulate Tournament"):
        with st.spinner("Simulating tournament..."):
            # Set up tournament with selected teams
            simulator.setup_tournament(tournament_format)
            if tournament_format == "World Cup":
                simulator.customize_tournament({
                    "groups": {"A": group_a_teams, "B": group_b_teams}
                })
            
            # Run simulation
            simulator.simulate_group_stage()
            simulator.simulate_knockout_stage()
            results = simulator.get_complete_simulation_results()
            winner = simulator.get_tournament_winner()
            
            # Display results
            st.subheader(f"Predicted Tournament Winner: {winner}")
            
            # Show group stage results
            st.subheader("Group Stage Results")
            display_group_results(results['group_stage'])
            
            # Show knockout stage results
            st.subheader("Knockout Stage Results")
            display_knockout_results(results['knockout_stage'])
```

Key UI components:
1. **Format Selection**: Dropdown to select tournament type
2. **Team Selection**: Choose teams for each group/league
3. **Simulate Button**: Triggers the tournament simulation
4. **Results Display**:
   - Predicted tournament winner
   - Group stage standings and results
   - Knockout stage bracket and results
   - Win probability for each team

## Player Analytics

This section provides detailed player statistics and analysis:

```python
# Simplified player analytics UI code
def show_player_analytics():
    st.header("Player Analytics")
    
    # Player search
    player_name = st.text_input("Search for a player")
    
    # Role and team filters
    col1, col2 = st.columns(2)
    with col1:
        role_filter = st.selectbox("Filter by Role", ["All", "Batsman", "Bowler", "All-rounder"])
    with col2:
        team_filter = st.selectbox("Filter by Team", ["All"] + teams_list)
    
    # Sort options
    sort_options = {
        "Batting": ["Runs", "Average", "Strike Rate"],
        "Bowling": ["Wickets", "Economy", "Bowling Average"]
    }
    sort_category = st.radio("Sort by Category", list(sort_options.keys()))
    sort_metric = st.selectbox("Sort Metric", sort_options[sort_category])
    
    # Get player data based on filters
    players_df = player_analytics.get_top_players(
        team=None if team_filter == "All" else team_filter,
        role=None if role_filter == "All" else role_filter.lower(),
        metric=get_sort_column(sort_category, sort_metric),
        limit=20
    )
    
    # Display player table
    st.dataframe(players_df)
    
    # Individual player analysis
    if player_name:
        player_stats = player_analytics.get_player_stats(player_name)
        if player_stats:
            st.subheader(f"Player Profile: {player_name}")
            
            # Player info
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Team:** {player_stats['team']}")
                st.write(f"**Role:** {player_stats['role']}")
                st.write(f"**Matches:** {player_stats['matches_played']}")
            
            # Performance charts
            st.subheader("Batting Performance")
            display_batting_chart(player_stats)
            
            st.subheader("Bowling Performance")
            display_bowling_chart(player_stats)
```

Key UI components:
1. **Player Search**: Text input to find specific players
2. **Filters**: Role and team dropdowns to filter player lists
3. **Sorting Options**: Controls for organizing player data
4. **Player Table**: DataTable showing multiple players' statistics
5. **Individual Player Profile**:
   - Detailed statistics
   - Performance charts for batting and bowling
   - Recent form analysis

## Live Match Predictor

This section allows prediction of ongoing matches:

```python
# Simplified live match predictor UI code
def show_live_match_predictor():
    st.header("Live Match Predictor")
    
    # Team selection
    col1, col2 = st.columns(2)
    with col1:
        batting_team = st.selectbox("Batting Team", teams_list)
    with col2:
        bowling_team = st.selectbox("Bowling Team", teams_list)
    
    # Match situation inputs
    st.subheader("Current Match Situation")
    col1, col2, col3 = st.columns(3)
    with col1:
        overs = st.number_input("Completed Overs", 0, 20, 10)
    with col2:
        runs = st.number_input("Runs Scored", 0, 300, 85)
    with col3:
        wickets = st.number_input("Wickets Lost", 0, 10, 3)
    
    # Target if second innings
    is_second_innings = st.checkbox("Is this the second innings?")
    if is_second_innings:
        target = st.number_input("Target Runs", 1, 300, 160)
    
    # Predict button
    if st.button("Calculate Win Probability"):
        # Create match situation dictionary
        match_situation = {
            "batting_team": batting_team,
            "bowling_team": bowling_team,
            "overs": overs,
            "runs": runs,
            "wickets": wickets,
            "is_second_innings": is_second_innings
        }
        if is_second_innings:
            match_situation["target"] = target
        
        # Get prediction
        prediction = predictor.predict_live_match(match_situation)
        
        # Display results
        st.subheader("Live Win Probability")
        col1, col2 = st.columns(2)
        with col1:
            st.metric(f"{batting_team} Win Probability", f"{prediction['batting_team_probability']*100:.1f}%")
        with col2:
            st.metric(f"{bowling_team} Win Probability", f"{prediction['bowling_team_probability']*100:.1f}%")
        
        # Win probability chart
        st.subheader("Win Probability Chart")
        display_win_probability_chart(prediction)
        
        # If second innings, show required run rate
        if is_second_innings:
            runs_needed = target - runs
            balls_left = (20 - overs) * 6
            if balls_left > 0:
                required_rate = (runs_needed / balls_left) * 6
                st.metric("Required Run Rate", f"{required_rate:.2f}")
```

Key UI components:
1. **Team Selection**: Dropdowns for batting and bowling teams
2. **Match Situation**: Inputs for current score, overs, and wickets
3. **Target Inputs**: For second innings predictions
4. **Calculate Button**: Triggers the live prediction
5. **Results Display**:
   - Current win probability for each team
   - Win probability chart showing how it changes over time
   - Required run rate and other match insights

## Team Analytics

This section provides detailed team statistics and comparisons:

```python
# Simplified team analytics UI code
def show_team_analytics():
    st.header("Team Analytics")
    
    # Team selection
    selected_team = st.selectbox("Select Team", teams_list)
    
    # Time period filter
    time_period = st.select_slider(
        "Time Period",
        options=["Last 6 months", "Last 1 year", "Last 2 years", "All time"]
    )
    
    # Get team statistics
    team_stats = team_analytics.get_team_stats(selected_team, time_period)
    
    # Display team overview
    st.subheader("Team Overview")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Matches", team_stats['matches_played'])
    with col2:
        st.metric("Win %", f"{team_stats['win_percentage']:.1f}%")
    with col3:
        st.metric("Avg Score", f"{team_stats['avg_runs']:.1f}")
    with col4:
        st.metric("Avg Wickets", f"{team_stats['avg_wickets']:.1f}")
    
    # Performance trends
    st.subheader("Performance Trends")
    display_performance_chart(team_stats['form_trend'])
    
    # Strengths and weaknesses
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Team Strengths")
        for strength in team_stats['strengths']:
            st.write(f"- {strength}")
    with col2:
        st.subheader("Team Weaknesses")
        for weakness in team_stats['weaknesses']:
            st.write(f"- {weakness}")
    
    # Head-to-head comparison
    st.subheader("Head-to-Head Comparison")
    compare_team = st.selectbox("Compare with", [t for t in teams_list if t != selected_team])
    h2h_stats = team_analytics.get_head_to_head_analysis(selected_team, compare_team)
    
    # Display head-to-head stats
    display_head_to_head_chart(h2h_stats)
```

Key UI components:
1. **Team Selection**: Dropdown to select a team
2. **Time Period Filter**: Slider to select analysis timeframe
3. **Team Overview**: Key metrics and statistics
4. **Performance Trends**: Charts showing recent form
5. **Strengths/Weaknesses**: Analysis of team capabilities
6. **Head-to-Head Comparison**: Comparison with another team

## Visualizations

The user interface includes several types of visualizations:

### 1. Probability Gauges

```python
# Simplified gauge chart function
def create_gauge_chart(value):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = value * 100,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Confidence Score"},
        gauge = {
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 33], 'color': "lightgray"},
                {'range': [33, 66], 'color': "gray"},
                {'range': [66, 100], 'color': "darkgray"}
            ]
        }
    ))
    st.plotly_chart(fig)
```

### 2. Win Probability Charts

```python
# Simplified win probability chart function
def display_win_probability_chart(prediction_data):
    # Create win probability data over overs
    overs = list(range(21))
    team1_probs = prediction_data['win_prob_progression']['team1']
    team2_probs = prediction_data['win_prob_progression']['team2']
    
    # Create plotly figure
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=overs, y=team1_probs,
        mode='lines',
        name=prediction_data['team1']
    ))
    fig.add_trace(go.Scatter(
        x=overs, y=team2_probs,
        mode='lines',
        name=prediction_data['team2']
    ))
    fig.update_layout(
        title="Win Probability Progression",
        xaxis_title="Overs",
        yaxis_title="Win Probability (%)",
        yaxis=dict(range=[0, 100])
    )
    st.plotly_chart(fig)
```

### 3. Player Performance Charts

```python
# Simplified player batting chart function
def display_batting_chart(player_stats):
    # Create data for radar chart
    categories = ['Runs', 'Average', 'Strike Rate', 'Consistency', 'Power Hitting']
    values = [
        normalize_value(player_stats['batting_runs'], 0, 3000),
        normalize_value(player_stats['batting_average'], 0, 60),
        normalize_value(player_stats['batting_strike_rate'], 0, 200),
        normalize_value(player_stats['consistency_score'], 0, 10),
        normalize_value(player_stats['boundary_percentage'], 0, 60)
    ]
    
    # Create radar chart
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name=player_stats['player']
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        )
    )
    st.plotly_chart(fig)
```

## Style and Appearance

The UI includes custom styling for a professional look:

```python
# Simplified styling code
def set_page_style():
    # Set page config
    st.set_page_config(
        page_title="T20 Cricket Predictor",
        page_icon="🏏",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply custom CSS
    st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .st-bw {
        background-color: #ffffff;
    }
    h1, h2, h3 {
        color: #0066cc;
    }
    .stButton>button {
        background-color: #0066cc;
        color: white;
    }
    </style>
    """, unsafe_allow_html=True)
```

## How to Extend the UI

If you want to add new features to the UI:

### 1. Add a New Tab

```python
# To add a new tab
def main():
    # Existing tabs
    tab1, tab2, tab3, tab4, tab5, tab6, new_tab = st.tabs([
        "Home", "Match Predictor", "Tournament Simulator", 
        "Player Analytics", "Live Match Predictor", "Team Analytics",
        "Your New Feature"  # New tab
    ])
    
    # Existing tab content handlers
    with tab1:
        show_home_page()
    # ... other tabs
    
    # Your new tab content
    with new_tab:
        show_your_new_feature()

def show_your_new_feature():
    st.header("Your New Feature")
    # Add your UI components here
```

### 2. Add New Visualizations

```python
# To add a new visualization
def display_your_new_chart(data):
    fig = go.Figure()
    # Add your chart configuration
    fig.add_trace(go.Bar(
        x=data['labels'],
        y=data['values'],
        name='Your Data'
    ))
    fig.update_layout(
        title="Your Chart Title",
        xaxis_title="X Axis Label",
        yaxis_title="Y Axis Label"
    )
    st.plotly_chart(fig)
```

## Key UI Functions Reference

Here are the main UI functions and their purposes:

- `main()`: Sets up the main page structure and tabs
- `show_home_page()`: Displays the home/landing page
- `show_match_predictor()`: Handles match prediction interface
- `show_tournament_simulator()`: Manages tournament simulation
- `show_player_analytics()`: Provides player statistics interface
- `show_live_match_predictor()`: Handles in-game predictions
- `show_team_analytics()`: Shows team statistical analysis

## Next Steps

Now that you understand how all parts of the system work, you might want to:

1. Try running the system yourself
2. Explore the code to see how everything fits together
3. Consider ways to extend or improve the system

---

*© 2025 T20 Predictor - Designed, Engineered and Developed by Noorain Raza*

*ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030*