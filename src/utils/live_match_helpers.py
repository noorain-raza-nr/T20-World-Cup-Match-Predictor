"""
Helper functions for live match visualization and data processing
"""

import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import pandas as pd

def create_live_match_progress_chart(match_data, prediction_data):
    """
    Create a progress chart for live matches showing current status
    
    Args:
        match_data: Live match data from API
        prediction_data: Prediction results
        
    Returns:
        Plotly figure object
    """
    scores = match_data.get('score', [])
    if not scores:
        return None
    
    latest_score = scores[-1]
    runs = latest_score.get('r', 0)
    wickets = latest_score.get('w', 0)
    overs = latest_score.get('o', 0)
    
    # Create gauge chart for match progress
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = overs,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Overs Completed"},
        delta = {'reference': 20},
        gauge = {
            'axis': {'range': [None, 20]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 6], 'color': "lightgray"},
                {'range': [6, 15], 'color': "gray"},
                {'range': [15, 20], 'color': "darkgray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 20
            }
        }
    ))
    
    fig.update_layout(height=300)
    return fig

def create_win_probability_timeline(match_data, prediction_data):
    """
    Create a timeline chart showing win probability changes
    
    Args:
        match_data: Live match data
        prediction_data: Prediction results
        
    Returns:
        Plotly figure object
    """
    team1 = prediction_data.get('team1', 'Team 1')
    team2 = prediction_data.get('team2', 'Team 2')
    team1_prob = prediction_data.get('team1_win_probability', 0.5)
    team2_prob = prediction_data.get('team2_win_probability', 0.5)
    
    # Create a simple probability chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=[team1, team2],
        y=[team1_prob * 100, team2_prob * 100],
        name='Win Probability',
        marker_color=['#1f77b4', '#ff7f0e'],
        text=[f'{team1_prob*100:.1f}%', f'{team2_prob*100:.1f}%'],
        textposition='auto'
    ))
    
    fig.update_layout(
        title='Current Win Probability',
        xaxis_title='Teams',
        yaxis_title='Win Probability (%)',
        yaxis=dict(range=[0, 100]),
        height=400
    )
    
    return fig

def create_match_summary_card(match_data, prediction_data):
    """
    Create a comprehensive match summary card
    
    Args:
        match_data: Live match data
        prediction_data: Prediction results
        
    Returns:
        Dictionary with formatted match summary
    """
    teams = match_data.get('teams', [])
    scores = match_data.get('score', [])
    
    summary = {
        'teams': teams,
        'venue': match_data.get('venue', 'Unknown'),
        'status': match_data.get('status', 'Unknown'),
        'series': match_data.get('series', 'Unknown'),
        'predicted_winner': prediction_data.get('predicted_winner', 'Unknown'),
        'confidence': prediction_data.get('confidence', 0),
        'match_type': prediction_data.get('prediction_type', 'unknown')
    }
    
    if scores:
        summary['current_scores'] = []
        for score in scores:
            summary['current_scores'].append({
                'inning': score.get('inning', ''),
                'runs': score.get('r', 0),
                'wickets': score.get('w', 0),
                'overs': score.get('o', 0)
            })
    
    return summary

def format_match_status(match_data):
    """
    Format match status for display
    
    Args:
        match_data: Live match data
        
    Returns:
        Formatted status string
    """
    match_started = match_data.get('matchStarted', False)
    match_ended = match_data.get('matchEnded', False)
    status = match_data.get('status', '')
    
    if match_ended:
        return "🏁 Match Completed"
    elif match_started:
        return f"🔴 Live: {status}"
    else:
        return f"⏳ Upcoming: {status}"

def calculate_required_run_rate(match_data):
    """
    Calculate required run rate for chasing team
    
    Args:
        match_data: Live match data
        
    Returns:
        Dictionary with run rate information
    """
    scores = match_data.get('score', [])
    
    if len(scores) < 2:
        return None
    
    first_innings = scores[0]
    second_innings = scores[1]
    
    target = first_innings.get('r', 0) + 1
    current_score = second_innings.get('r', 0)
    current_overs = second_innings.get('o', 0)
    
    remaining_runs = target - current_score
    remaining_overs = 20 - current_overs
    
    if remaining_overs <= 0:
        return {
            'target': target,
            'current_score': current_score,
            'remaining_runs': remaining_runs,
            'required_rate': 0,
            'status': 'Match Over'
        }
    
    required_rate = remaining_runs / remaining_overs
    
    return {
        'target': target,
        'current_score': current_score,
        'remaining_runs': remaining_runs,
        'remaining_overs': remaining_overs,
        'required_rate': required_rate,
        'status': 'Chasing'
    }

def get_match_momentum(match_data, prediction_data):
    """
    Calculate match momentum indicators
    
    Args:
        match_data: Live match data
        prediction_data: Prediction results
        
    Returns:
        Dictionary with momentum indicators
    """
    scores = match_data.get('score', [])
    
    if not scores:
        return {'momentum': 'neutral', 'indicator': '➡️'}
    
    latest_score = scores[-1]
    runs = latest_score.get('r', 0)
    wickets = latest_score.get('w', 0)
    overs = latest_score.get('o', 0)
    
    if overs > 0:
        current_rate = runs / overs
        
        if current_rate > 8.5:
            return {'momentum': 'strong_batting', 'indicator': '🔥', 'description': 'Strong batting performance'}
        elif current_rate > 7.0:
            return {'momentum': 'good_batting', 'indicator': '📈', 'description': 'Good scoring rate'}
        elif current_rate < 5.5:
            return {'momentum': 'bowling_dominant', 'indicator': '🎯', 'description': 'Bowling team on top'}
        else:
            return {'momentum': 'balanced', 'indicator': '⚖️', 'description': 'Balanced contest'}
    
    return {'momentum': 'neutral', 'indicator': '➡️', 'description': 'Match starting'}