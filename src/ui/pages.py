"""
UI Pages Module

This module defines the different pages for the T20 Cricket Predictor Streamlit application.
Each function renders a specific page of the application.
"""

import streamlit as st
import pandas as pd
from src.ui.components import (
    header, match_predictor_ui, tournament_simulator_ui,
    player_analytics_ui, stats_dashboard_ui
)

def home_page():
    """
    Render the home page of the application.
    """
    header("T20 Cricket Predictor", "Advanced Cricket Analytics and Prediction Platform")
    
    # Introduction
    st.write("""
    Welcome to the T20 Cricket Predictor - an advanced analytics platform for T20 cricket! 
    
    This application uses machine learning and data analysis to provide insights and predictions 
    for T20 cricket matches, tournaments, and player performances.
    """)
    
    # Main features
    st.write("### Main Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        #### Match Prediction
        - Predict outcomes between any two teams
        - View win probability analysis
        - Analyze head-to-head statistics
        
        #### Tournament Simulation
        - Simulate entire tournaments
        - Customize tournament formats
        - View bracket visualizations
        """)
    
    with col2:
        st.markdown("""
        #### Player Analytics
        - View detailed player statistics
        - Compare players across teams
        - Predict player performance
        
        #### Statistics Dashboard
        - Team performance analysis
        - Match statistics visualization
        - Venue analysis and insights
        """)
    
    # Getting started
    st.write("### Getting Started")
    st.write("""
    Choose a tab from the sidebar to get started. Each tab provides different features and analyses:
    
    1. **Match Prediction**: Get predictions for any T20 match between two teams
    2. **Tournament Simulation**: Simulate entire tournaments with customizable settings
    3. **Player Analytics**: Analyze individual player performances and statistics
    4. **Statistics Dashboard**: View comprehensive team and tournament statistics
    """)
    
    # Information
    st.info("This application uses real data from T20 international matches for predictions and analysis.")

def match_prediction_page(teams, predictor):
    """
    Render the match prediction page.
    
    Args:
        teams: List of team names
        predictor: MatchPredictor instance
    """
    header("Match Prediction", "Predict outcomes between any two T20 teams")
    
    # Introduction
    st.write("""
    This page allows you to predict the outcome of a T20 match between any two international teams. 
    The prediction is based on historical performance, team strengths, player statistics, and other factors.
    """)
    
    # Match predictor interface
    match_predictor_ui(teams, predictor)

def tournament_simulation_page(teams, tournament_simulator):
    """
    Render the tournament simulation page.
    
    Args:
        teams: List of team names
        tournament_simulator: TournamentSimulator instance
    """
    header("Tournament Simulation", "Simulate entire T20 tournaments with customizable settings")
    
    # Introduction
    st.write("""
    This page allows you to simulate entire T20 tournaments with customizable settings. 
    You can choose from predefined tournament formats like World Cup or IPL, or create your own custom tournament.
    """)
    
    # Initialize tournament configuration state if it doesn't exist
    if 'tournament_configured' not in st.session_state:
        st.session_state.tournament_configured = False
    
    # Tournament simulator interface
    tournament_simulator_ui(teams, tournament_simulator)

def player_analytics_page(player_analytics):
    """
    Render the player analytics page.
    
    Args:
        player_analytics: PlayerAnalytics instance
    """
    header("Player Analytics", "Analyze individual player performances and statistics")
    
    # Introduction
    st.write("""
    This page provides detailed analysis of individual player performances and statistics.
    You can view player statistics, compare players, and analyze team player contributions.
    """)
    
    # Player analytics interface
    player_analytics_ui(player_analytics)

def statistics_dashboard_page(predictor, matches_df):
    """
    Render the statistics dashboard page.
    
    Args:
        predictor: MatchPredictor instance
        matches_df: DataFrame with match data
    """
    header("Statistics Dashboard", "Comprehensive T20 cricket statistics and analysis")
    
    # Introduction
    st.write("""
    This dashboard provides comprehensive statistics and analysis of T20 cricket.
    You can analyze team performance, match statistics, and venue analysis.
    """)
    
    # Statistics dashboard interface
    stats_dashboard_ui(predictor, matches_df)

def about_page():
    """
    Render the about page with information about the application.
    """
    header("About T20 Cricket Predictor", "Information about this application")
    
    st.write("""
    ## About This Project
    
    The T20 Cricket Predictor is an advanced analytics platform for T20 cricket, designed to provide 
    insights and predictions using machine learning and data analysis.
    
    ### Data Sources
    
    This application uses real match data from cricsheet.org, which provides ball-by-ball data 
    for T20 international matches. The data is processed and analyzed to extract meaningful insights 
    and train prediction models.
    
    ### Technologies Used
    
    - **Python**: Core programming language
    - **Streamlit**: Web application framework
    - **Pandas & NumPy**: Data manipulation and analysis
    - **Scikit-learn & XGBoost**: Machine learning models
    - **Plotly & Matplotlib**: Data visualization
    
    ### Features
    
    - **Match Prediction**: Predict outcomes between any two teams
    - **Tournament Simulation**: Simulate entire tournaments with customizable settings
    - **Player Analytics**: Analyze individual player performances and statistics
    - **Statistics Dashboard**: View comprehensive team and tournament statistics
    
    ### Methodology
    
    The prediction model is trained on historical T20 international match data, taking into account 
    various factors such as team strengths, player performance, venue statistics, and recent form. 
    The model is regularized and validated using cross-validation to ensure accurate predictions.
    
    Player analytics are based on comprehensive player statistics extracted from match data, 
    including batting and bowling performances, form analysis, and player roles.
    
    ### Limitations
    
    While the application uses real data and advanced analytics, predictions are probabilistic 
    in nature and cannot account for all factors that influence cricket matches, such as weather 
    conditions, injuries, or strategic decisions.
    
    ### Feedback and Suggestions
    
    If you have any feedback or suggestions for improving this application, please reach out 
    to the development team.
    """)
    
    st.write("### Developer Information")
    
    st.markdown("""
    Designed, Engineered and Developed by Noorain Raza
    
    © 2025 All Rights Reserved
    """)