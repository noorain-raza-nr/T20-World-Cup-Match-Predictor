import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Union, Optional, Tuple, Any

def create_win_probability_chart(team1, team2, probabilities):
    """Create an enhanced bar chart for win probabilities with confidence indicator"""
    prob1 = probabilities['team1_prob'] * 100
    prob2 = probabilities['team2_prob'] * 100
    confidence = probabilities.get('confidence_score', 0) * 100

    fig = go.Figure()

    # Add main probability bars
    fig.add_trace(go.Bar(
        x=[team1, team2],
        y=[prob1, prob2],
        marker_color=['#1f77b4', '#ff7f0e'],
        text=[f"{prob1:.1f}%", f"{prob2:.1f}%"],
        textposition='auto',
        name='Win Probability'
    ))

    # Add confidence indicator
    fig.add_trace(go.Scatter(
        x=[team1, team2],
        y=[confidence, confidence],
        mode='lines+markers',
        line=dict(color='green', width=2, dash='dash'),
        name='Confidence Level',
        hovertemplate='Confidence: %{y:.1f}%'
    ))

    fig.update_layout(
        title={
            'text': f"Win Probability (%) - Confidence: {confidence:.1f}%",
            'y': 0.9,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        yaxis_title="Probability (%)",
        yaxis_range=[0, 100],
        showlegend=True,
        height=400,
        barmode='group'
    )

    return fig

def create_team_performance_trend(matches_df, team):
    """Create a line chart showing team's performance trend over time"""
    team_matches = matches_df[
        (matches_df['team1'] == team) | (matches_df['team2'] == team)
    ].sort_values('date')

    # Calculate rolling win rate
    wins = (team_matches['winner'] == team).astype(int)
    rolling_win_rate = wins.rolling(window=5, min_periods=1).mean() * 100

    fig = go.Figure()

    # Add rolling win rate line
    fig.add_trace(go.Scatter(
        x=team_matches['date'],
        y=rolling_win_rate,
        mode='lines+markers',
        name='Win Rate (5-match rolling average)',
        line=dict(color='#2ecc71', width=2)
    ))

    fig.update_layout(
        title=f"{team} Performance Trend",
        xaxis_title="Date",
        yaxis_title="Win Rate (%)",
        yaxis_range=[0, 100],
        height=300,
        showlegend=True
    )

    return fig

def create_head_to_head_stats(matches_df, team1, team2):
    """Create a comparison bar chart for head-to-head statistics"""
    h2h_matches = matches_df[
        ((matches_df['team1'] == team1) & (matches_df['team2'] == team2)) |
        ((matches_df['team1'] == team2) & (matches_df['team2'] == team1))
    ]

    team1_wins = len(h2h_matches[h2h_matches['winner'] == team1])
    team2_wins = len(h2h_matches[h2h_matches['winner'] == team2])

    # Calculate average scores
    team1_avg_runs = h2h_matches[h2h_matches['team1'] == team1]['team1_runs'].mean()
    team2_avg_runs = h2h_matches[h2h_matches['team2'] == team2]['team2_runs'].mean()

    if pd.isna(team1_avg_runs): team1_avg_runs = 0
    if pd.isna(team2_avg_runs): team2_avg_runs = 0

    # Create grouped bar chart
    fig = go.Figure(data=[
        go.Bar(name='Wins', x=[team1, team2], y=[team1_wins, team2_wins],
               marker_color=['#1f77b4', '#ff7f0e']),
        go.Bar(name='Avg Runs', x=[team1, team2], y=[team1_avg_runs, team2_avg_runs],
               marker_color=['#2ecc71', '#e74c3c'])
    ])

    fig.update_layout(
        title="Head-to-Head Comparison",
        barmode='group',
        height=400
    )

    return fig

def create_feature_importance_chart(feature_names, importance_scores):
    """Create a bar chart showing feature importance in prediction"""
    if importance_scores is None:
        return None

    # Sort features by importance
    sorted_idx = importance_scores.argsort()
    pos = range(len(feature_names))

    fig = go.Figure(data=[
        go.Bar(
            x=importance_scores[sorted_idx],
            y=[feature_names[i] for i in sorted_idx],
            orientation='h',
            marker_color='#3498db'
        )
    ])

    fig.update_layout(
        title="Feature Importance in Prediction",
        xaxis_title="Importance Score",
        yaxis_title="Feature",
        height=400
    )

    return fig

def create_team_stats_radar(stats, team_name):
    """Create a radar chart for team statistics"""
    categories = [
        'Win Rate', 
        'Recent Form',
        'Avg Runs',
        'Avg Wickets',
        'Total Matches'
    ]

    # Normalize values to 0-100 scale for better visualization
    values = [
        stats['win_rate'] * 100,  # Already a percentage
        stats['recent_form'] * 100 if 'recent_form' in stats else stats['win_rate'] * 100,  # Use win rate if recent form not available
        min(100, (stats['avg_runs'] / 200) * 100),  # Normalize runs to 0-100 scale
        min(100, (stats['avg_wickets'] / 10) * 100),  # Normalize wickets to 0-100 scale
        min(100, (stats['matches_played'] / 100) * 100)  # Normalize matches to 0-100 scale
    ]

    fig = go.Figure(data=go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name=team_name
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]  # Set fixed range for better comparison
            )),
        showlegend=False,
        height=400
    )

    return fig

# New player analytics visualization functions

def create_player_performance_chart(player_data):
    """Create a performance chart for a player showing key metrics"""
    # Create gauges for key performance indicators
    fig = go.Figure()
    
    # Batting rating gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=player_data['batting_rating'],
        domain={'x': [0, 0.32], 'y': [0, 1]},
        title={'text': "Batting Rating"},
        gauge={
            'axis': {'range': [0, 10], 'tickwidth': 1},
            'bar': {'color': "#1f77b4"},
            'steps': [
                {'range': [0, 3], 'color': "#f2f2f2"},
                {'range': [3, 7], 'color': "#d9f0ff"},
                {'range': [7, 10], 'color': "#9ad3ff"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 2},
                'thickness': 0.75,
                'value': 7
            }
        }
    ))
    
    # Bowling rating gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=player_data['bowling_rating'],
        domain={'x': [0.34, 0.66], 'y': [0, 1]},
        title={'text': "Bowling Rating"},
        gauge={
            'axis': {'range': [0, 10], 'tickwidth': 1},
            'bar': {'color': "#ff7f0e"},
            'steps': [
                {'range': [0, 3], 'color': "#f2f2f2"},
                {'range': [3, 7], 'color': "#ffeccc"},
                {'range': [7, 10], 'color': "#ffc266"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 2},
                'thickness': 0.75,
                'value': 7
            }
        }
    ))
    
    # Overall rating gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number",
        value=player_data['overall_rating'],
        domain={'x': [0.68, 1], 'y': [0, 1]},
        title={'text': "Overall Rating"},
        gauge={
            'axis': {'range': [0, 10], 'tickwidth': 1},
            'bar': {'color': "#2ca02c"},
            'steps': [
                {'range': [0, 3], 'color': "#f2f2f2"},
                {'range': [3, 7], 'color': "#d4f2d4"},
                {'range': [7, 10], 'color': "#99df99"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 2},
                'thickness': 0.75,
                'value': 7
            }
        }
    ))
    
    fig.update_layout(
        title={
            'text': f"{player_data['player_name']} - Performance Ratings",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        height=300,
        margin=dict(l=30, r=30, t=50, b=30)
    )
    
    return fig

def create_player_stats_comparison(player_stats, category='batting'):
    """Create bar charts comparing player statistics"""
    if not player_stats:
        return None
        
    player_names = [p['player_name'] for p in player_stats]
    
    if category == 'batting':
        # Create batting comparison chart
        batting_avg = [p['batting']['avg_runs_per_match'] for p in player_stats]
        strike_rate = [p['batting']['strike_rate'] for p in player_stats]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=player_names,
            y=batting_avg,
            name='Avg. Runs',
            marker_color='#1f77b4'
        ))
        
        fig.add_trace(go.Scatter(
            x=player_names,
            y=strike_rate,
            name='Strike Rate',
            mode='lines+markers',
            marker=dict(size=10),
            line=dict(color='#ff7f0e', width=3),
            yaxis='y2'
        ))
        
        fig.update_layout(
            title="Batting Performance Comparison",
            yaxis=dict(
                title="Average Runs",
                titlefont=dict(color='#1f77b4'),
                tickfont=dict(color='#1f77b4'),
                side='left'
            ),
            yaxis2=dict(
                title="Strike Rate",
                titlefont=dict(color='#ff7f0e'),
                tickfont=dict(color='#ff7f0e'),
                overlaying='y',
                side='right'
            ),
            height=400,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
    
    else:  # bowling stats
        # Create bowling comparison chart
        econ_rate = [p['bowling']['economy_rate'] for p in player_stats]
        avg_wickets = [p['bowling']['avg_wickets_per_match'] for p in player_stats]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=player_names,
            y=avg_wickets,
            name='Avg. Wickets',
            marker_color='#2ca02c'
        ))
        
        fig.add_trace(go.Scatter(
            x=player_names,
            y=econ_rate,
            name='Economy Rate',
            mode='lines+markers',
            marker=dict(size=10),
            line=dict(color='#d62728', width=3),
            yaxis='y2'
        ))
        
        fig.update_layout(
            title="Bowling Performance Comparison",
            yaxis=dict(
                title="Average Wickets",
                titlefont=dict(color='#2ca02c'),
                tickfont=dict(color='#2ca02c'),
                side='left'
            ),
            yaxis2=dict(
                title="Economy Rate",
                titlefont=dict(color='#d62728'),
                tickfont=dict(color='#d62728'),
                overlaying='y',
                side='right'
            ),
            height=400,
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
    
    return fig

def create_player_form_trend(performance_trend, player_name):
    """Create a line chart showing player's form over recent matches"""
    if not performance_trend or 'dates' not in performance_trend:
        return None
        
    dates = performance_trend['dates']
    runs = performance_trend['runs']
    wickets = performance_trend['wickets']
    
    # Create dual axis chart
    fig = go.Figure()
    
    # Add runs line
    fig.add_trace(go.Scatter(
        x=dates,
        y=runs,
        mode='lines+markers',
        name='Runs Scored',
        line=dict(color='#1f77b4', width=3),
        marker=dict(size=8)
    ))
    
    # Add wickets line on secondary axis
    fig.add_trace(go.Scatter(
        x=dates,
        y=wickets,
        mode='lines+markers',
        name='Wickets Taken',
        line=dict(color='#ff7f0e', width=3, dash='dot'),
        marker=dict(size=8, symbol='diamond'),
        yaxis='y2'
    ))
    
    # Update layout with dual axes
    fig.update_layout(
        title=f"{player_name} Recent Form Trend",
        xaxis_title="Match Date",
        yaxis=dict(
            title=dict(text="Runs Scored", font=dict(color='#1f77b4')),
            tickfont=dict(color='#1f77b4'),
            side='left'
        ),
        yaxis2=dict(
            title=dict(text="Wickets Taken", font=dict(color='#ff7f0e')),
            tickfont=dict(color='#ff7f0e'),
            overlaying='y',
            side='right',
            range=[0, max(wickets) + 1 if wickets and max(wickets) > 0 else 5]
        ),
        height=400,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

def create_player_prediction_chart(prediction):
    """Create a visualization of a player's predicted performance"""
    if 'error' in prediction:
        return None
        
    # Create a figure with subplots
    fig = make_subplots(rows=1, cols=2, 
                      specs=[[{"type": "indicator"}, {"type": "indicator"}]],
                      subplot_titles=("Predicted Runs", "Predicted Wickets"))
    
    # Add runs indicator
    fig.add_trace(go.Indicator(
        mode="number+gauge+delta",
        value=prediction['predicted_runs'],
        delta = {'reference': prediction['predicted_runs'] * 0.8, 'relative': True},
        gauge = {
            'shape': "bullet",
            'axis': {'range': [0, prediction['predicted_runs'] * 2]},
            'bar': {'color': "#1f77b4"}
        },
        domain = {'x': [0.05, 0.5], 'y': [0.1, 0.9]}
    ), 1, 1)
    
    # Add wickets indicator  
    fig.add_trace(go.Indicator(
        mode="number+gauge+delta",
        value=prediction['predicted_wickets'],
        delta = {'reference': prediction['predicted_wickets'] * 0.8, 'relative': True},
        gauge = {
            'shape': "bullet",
            'axis': {'range': [0, 5]},
            'bar': {'color': "#ff7f0e"}
        },
        domain = {'x': [0.55, 1], 'y': [0.1, 0.9]}
    ), 1, 2)
    
    # Update layout
    fig.update_layout(
        title={
            'text': f"Predicted Performance: {prediction['player_name']}",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        height=250,
        margin=dict(l=30, r=30, t=100, b=30)
    )
    
    return fig

def create_player_contribution_chart(contribution_data, team_name):
    """Create a pie chart showing player contributions to team success"""
    if not contribution_data or 'top_contributors' not in contribution_data:
        return None
    
    contributors = contribution_data['top_contributors']
    
    # Extract player names and overall contributions
    names = [item['player'] for item in contributors]
    contribution_values = [item['overall_contribution'] for item in contributors]
    
    # Create pie chart
    fig = go.Figure(data=[go.Pie(
        labels=names,
        values=contribution_values,
        hole=.3,
        textinfo='label+percent',
        insidetextorientation='radial',
        textfont_size=12,
        marker=dict(
            colors=px.colors.qualitative.Plotly,
            line=dict(color='#FFFFFF', width=2)
        )
    )])
    
    fig.update_layout(
        title={
            'text': f"{team_name} Player Contribution Analysis",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        height=400,
        margin=dict(l=30, r=30, t=80, b=30),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.1,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

def create_matchup_analysis_chart(matchups_data):
    """Create a visualization of key player matchups between teams"""
    if not matchups_data or 'key_matchups' not in matchups_data or not matchups_data['key_matchups']:
        return None
    
    # Extract data for visualization
    batsmen = [m['batsman'] for m in matchups_data['key_matchups']]
    bowlers = [m['bowler'] for m in matchups_data['key_matchups']]
    advantages = [m['advantage'] for m in matchups_data['key_matchups']]
    
    # Assign numeric values for advantage (for color coding)
    advantage_values = [1 if adv == 'batsman' else -1 if adv == 'bowler' else 0 for adv in advantages]
    text_labels = [f"{batsmen[i]} vs {bowlers[i]}: {advantages[i].capitalize()} advantage" for i in range(len(batsmen))]
    
    # Create figure
    fig = go.Figure()
    
    # Add heatmap-style visualization
    fig.add_trace(go.Heatmap(
        z=[advantage_values],
        x=list(range(len(batsmen))),
        y=['Matchups'],
        colorscale=[
            [0, 'rgb(178, 24, 43)'],  # red for bowler advantage
            [0.5, 'rgb(247, 247, 247)'],  # white for neutral
            [1, 'rgb(5, 48, 97)']  # blue for batsman advantage
        ],
        showscale=False,
        text=[text_labels],
        hoverinfo='text'
    ))
    
    # Add custom x-axis labels
    fig.update_layout(
        title={
            'text': f"Key Player Matchups: {matchups_data['team1']} vs {matchups_data['team2']}",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        xaxis=dict(
            tickmode='array',
            tickvals=list(range(len(batsmen))),
            ticktext=text_labels,
            tickangle=45
        ),
        yaxis=dict(
            showticklabels=False
        ),
        height=300,
        margin=dict(l=30, r=30, t=80, b=120)
    )
    
    return fig

def create_tournament_bracket(knockout_results, tournament_name="T20 World Cup"):
    """
    Create an interactive tournament bracket visualization.
    
    Args:
        knockout_results: Dictionary with knockout stage results
        tournament_name: Name of the tournament
        
    Returns:
        Plotly figure with tournament bracket visualization
    """
    if not knockout_results:
        return None
    
    # Determine the number of rounds and matches
    rounds = list(knockout_results.keys())
    
    # Create figure
    fig = go.Figure()
    
    # Colors for match nodes and connecting lines
    node_color = "rgb(33, 97, 140)"  # Deeper blue for nodes
    line_color = "rgba(33, 97, 140, 0.6)"  # Matching blue with higher opacity for lines
    winner_color = "rgb(41, 128, 185)"  # Highlight color for winners
    
    # Set up x-coordinates for each round
    x_positions = {}
    for i, round_name in enumerate(rounds):
        x_positions[round_name] = i * 1.5
    
    # Calculate total y-coordinates needed
    total_teams = len(knockout_results[rounds[0]]) * 2
    y_step = 1.0
    
    # Track all teams for node positions
    team_positions = {}
    
    # Add nodes and connections for each round
    for round_idx, round_name in enumerate(rounds):
        matches = knockout_results[round_name]
        y_start = (total_teams - len(matches) * 2) * y_step / 2
        
        for match_idx, match in enumerate(matches):
            team1 = match["team1"]
            team2 = match["team2"]
            winner = match["winner"]
            team1_prob = round(match["team1_probability"] * 100)
            team2_prob = round(match["team2_probability"] * 100)
            
            # Calculate y-positions for this match
            team1_y = y_start + match_idx * 2 * y_step
            team2_y = team1_y + y_step
            
            # Store team positions for this round
            team_positions[(team1, round_name)] = (x_positions[round_name], team1_y)
            team_positions[(team2, round_name)] = (x_positions[round_name], team2_y)
            
            # Add team nodes
            fig.add_trace(go.Scatter(
                x=[x_positions[round_name]],
                y=[team1_y],
                mode="markers+text",
                marker=dict(
                    size=18, 
                    color=winner_color if winner == team1 else "rgba(33, 97, 140, 0.25)",
                    line=dict(color="white", width=1)
                ),
                text=team1,
                textposition="middle right",
                hoverinfo="text",
                hovertext=f"{team1} ({team1_prob}% win probability)",
                name=team1
            ))
            
            fig.add_trace(go.Scatter(
                x=[x_positions[round_name]],
                y=[team2_y],
                mode="markers+text",
                marker=dict(
                    size=18, 
                    color=winner_color if winner == team2 else "rgba(33, 97, 140, 0.25)",
                    line=dict(color="white", width=1)
                ),
                text=team2,
                textposition="middle right",
                hoverinfo="text",
                hovertext=f"{team2} ({team2_prob}% win probability)",
                name=team2
            ))
            
            # Add connection between teams
            fig.add_trace(go.Scatter(
                x=[x_positions[round_name], x_positions[round_name], x_positions[round_name] + 0.2],
                y=[team1_y, team2_y, (team1_y + team2_y) / 2],
                mode="lines",
                line=dict(color=line_color, width=1),
                hoverinfo="none",
                showlegend=False
            ))
            
            # If not the final round, add connection to next round
            if round_idx < len(rounds) - 1:
                next_round = rounds[round_idx + 1]
                # This will be used by the next round's trace creation
                team_positions[(winner, next_round)] = (
                    x_positions[next_round], 
                    (y_start + match_idx * y_step * 2) * (total_teams / (len(matches) * 2)) * 0.5
                )
    
    # Add title and layout
    fig.update_layout(
        title={
            'text': f"{tournament_name}: Tournament Bracket",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        showlegend=False,
        height=500,
        width=1000,
        xaxis=dict(
            showticklabels=False,
            zeroline=False,
            showgrid=False
        ),
        yaxis=dict(
            showticklabels=False,
            zeroline=False,
            showgrid=False
        ),
        plot_bgcolor="white",
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    # Add round labels
    for round_name, x_pos in x_positions.items():
        # Convert round name for display
        display_name = round_name.replace("_", " ").title()
        
        fig.add_annotation(
            x=x_pos,
            y=total_teams * y_step,  # Position above the bracket
            text=display_name,
            showarrow=False,
            font=dict(size=14)
        )
    
    return fig

def create_tournament_standings_table(group_results, group_name=None):
    """
    Create a formatted table showing tournament group standings.
    
    Args:
        group_results: Dictionary or list with group standings
        group_name: Optional group name for filtering
        
    Returns:
        Plotly figure with standings table
    """
    if not group_results:
        return None
    
    # Process the data based on structure
    if isinstance(group_results, dict) and group_name:
        # Filter to specific group
        if group_name in group_results:
            standings = group_results[group_name]
        else:
            return None
    elif isinstance(group_results, dict) and not group_name:
        # Take first group if none specified
        group_name = list(group_results.keys())[0]
        standings = group_results[group_name]
    else:
        # Assume it's already a list of standings
        standings = group_results
        group_name = "League Standings"
    
    # Extract data for table
    teams = [item["team"] for item in standings]
    played = [item["matches_played"] for item in standings]
    wins = [item["wins"] for item in standings]
    losses = [item["losses"] for item in standings]
    points = [item["points"] for item in standings]
    net_run_rates = [item["net_run_rate"] for item in standings]
    
    # Create a custom table using go.Table
    fig = go.Figure(data=[go.Table(
        header=dict(
            values=['Rank', 'Team', 'P', 'W', 'L', 'Pts', 'NRR'],
            fill_color='rgba(33, 97, 140, 0.8)',
            align='center',
            font=dict(color='white', size=14)
        ),
        cells=dict(
            values=[
                list(range(1, len(teams) + 1)),
                teams,
                played,
                wins,
                losses,
                points,
                net_run_rates
            ],
            fill_color=[
                ['rgba(33, 97, 140, 0.15)'] * 2 + ['rgba(255, 255, 255, 0.8)'] * (len(teams) - 2)
                if len(teams) > 2 else ['rgba(33, 97, 140, 0.15)'] * len(teams)
            ],
            align='center',
            font=dict(size=13)
        )
    )])
    
    # Update layout
    fig.update_layout(
        title={
            'text': f"Group {group_name}" if "Group" not in group_name else group_name,
            'y': 0.9,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        margin=dict(l=10, r=10, t=60, b=10),
        height=max(130 + 30 * len(teams), 200)
    )
    
    return fig

def create_team_radar_chart(team_stats, comparison_team_stats=None):
    """
    Create a radar chart for team statistics comparison.
    
    Args:
        team_stats: Dictionary with team statistics
        comparison_team_stats: Optional dictionary with comparison team statistics
        
    Returns:
        Plotly figure with radar chart
    """
    if not team_stats:
        return None
    
    # Define the metrics to include in the radar chart
    metrics = [
        'batting_avg', 'batting_sr', 'bowling_economy', 'bowling_avg',
        'winning_percentage', 'boundary_percentage', 'dot_ball_percentage'
    ]
    
    # Normalize metrics for radar chart (0-1 scale)
    def normalize_metrics(stats):
        norm_stats = {}
        # Define ideal values and scaling
        ideal_values = {
            'batting_avg': 45,  # Higher is better
            'batting_sr': 150,  # Higher is better
            'bowling_economy': 4,  # Lower is better (will invert)
            'bowling_avg': 15,  # Lower is better (will invert)
            'winning_percentage': 100,  # Higher is better
            'boundary_percentage': 25,  # Higher is better
            'dot_ball_percentage': 20  # Lower is better (will invert)
        }
        
        for metric in metrics:
            if metric in stats:
                if metric in ['bowling_economy', 'bowling_avg', 'dot_ball_percentage']:
                    # Invert metrics where lower is better
                    ideal = ideal_values[metric]
                    norm_stats[metric] = max(0, min(1, ideal / max(stats[metric], 0.1)))
                else:
                    # Scale metrics where higher is better
                    ideal = ideal_values[metric]
                    norm_stats[metric] = max(0, min(1, stats[metric] / ideal))
            else:
                norm_stats[metric] = 0
        
        return norm_stats
    
    # Normalize the main team stats
    norm_stats = normalize_metrics(team_stats)
    
    # Create friendlier display labels
    display_labels = {
        'batting_avg': 'Batting Average',
        'batting_sr': 'Batting Strike Rate',
        'bowling_economy': 'Bowling Economy',
        'bowling_avg': 'Bowling Average',
        'winning_percentage': 'Win %',
        'boundary_percentage': 'Boundary %',
        'dot_ball_percentage': 'Dot Ball %'
    }
    
    # Prepare data for radar chart
    categories = [display_labels[m] for m in metrics]
    
    # Create the radar chart
    fig = go.Figure()
    
    # Add main team trace
    fig.add_trace(go.Scatterpolar(
        r=[norm_stats[m] * 10 for m in metrics],  # Scale to 0-10 for display
        theta=categories,
        fill='toself',
        name=team_stats.get('team', 'Team 1'),
        line_color='rgb(33, 97, 140)',
        fillcolor='rgba(33, 97, 140, 0.2)'
    ))
    
    # Add comparison team if provided
    if comparison_team_stats:
        norm_comp_stats = normalize_metrics(comparison_team_stats)
        fig.add_trace(go.Scatterpolar(
            r=[norm_comp_stats[m] * 10 for m in metrics],  # Scale to 0-10 for display
            theta=categories,
            fill='toself',
            name=comparison_team_stats.get('team', 'Team 2'),
            line_color='rgb(228, 26, 28)',
            fillcolor='rgba(228, 26, 28, 0.2)'
        ))
    
    # Update layout
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 10]
            )
        ),
        title={
            'text': "Team Strength Analysis" if not comparison_team_stats 
                   else f"Team Comparison: {team_stats.get('team', 'Team 1')} vs {comparison_team_stats.get('team', 'Team 2')}",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        height=500,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.1,
            xanchor="center",
            x=0.5
        )
    )
    
    return fig

def create_venue_heatmap(matches_df, metric='runs'):
    """
    Create a heatmap visualization of team performance at different venues.
    
    Args:
        matches_df: DataFrame with match data
        metric: Performance metric to visualize (runs, wickets, wins)
        
    Returns:
        Plotly figure with heatmap visualization
    """
    if matches_df is None or matches_df.empty:
        return None
    
    # Filter to matches with valid venue information
    valid_matches = matches_df[matches_df['venue'].notna()]
    if valid_matches.empty:
        return None
    
    # Get top venues by match count
    venue_counts = valid_matches['venue'].value_counts()
    top_venues = venue_counts[venue_counts >= 5].index.tolist()  # Venues with at least 5 matches
    
    if not top_venues:
        top_venues = venue_counts.nlargest(10).index.tolist()
    
    # Filter to matches at top venues
    venue_matches = valid_matches[valid_matches['venue'].isin(top_venues)]
    
    # Get teams that have played at these venues
    teams = list(set(list(venue_matches['team1']) + list(venue_matches['team2'])))
    teams.sort()
    
    # Initialize data structure for heatmap
    heatmap_data = {}
    for team in teams:
        heatmap_data[team] = {}
        for venue in top_venues:
            heatmap_data[team][venue] = {
                'matches': 0,
                'runs': 0,
                'wickets': 0,
                'wins': 0
            }
    
    # Populate data
    for _, match in venue_matches.iterrows():
        venue = match['venue']
        team1 = match['team1']
        team2 = match['team2']
        winner = match.get('winner', None)
        
        # Update match count
        heatmap_data[team1][venue]['matches'] += 1
        heatmap_data[team2][venue]['matches'] += 1
        
        # Update runs and wickets if available
        t1_runs = match.get('team1_runs', 0)
        t2_runs = match.get('team2_runs', 0)
        t1_wickets = match.get('team1_wickets', 0)
        t2_wickets = match.get('team2_wickets', 0)
        
        heatmap_data[team1][venue]['runs'] += t1_runs
        heatmap_data[team2][venue]['runs'] += t2_runs
        heatmap_data[team1][venue]['wickets'] += t1_wickets
        heatmap_data[team2][venue]['wickets'] += t2_wickets
        
        # Update wins
        if winner == team1:
            heatmap_data[team1][venue]['wins'] += 1
        elif winner == team2:
            heatmap_data[team2][venue]['wins'] += 1
    
    # Create matrices for heatmap
    z_matrix = []
    hover_texts = []
    
    for team in teams:
        z_row = []
        hover_row = []
        for venue in top_venues:
            team_venue_data = heatmap_data[team][venue]
            matches = team_venue_data['matches']
            
            if matches == 0:
                z_row.append(None)  # No data
                hover_row.append(f"{team} has not played at {venue}")
                continue
            
            if metric == 'runs':
                value = round(team_venue_data['runs'] / matches, 1)  # Average runs per match
                hover_row.append(f"{team} at {venue}:<br>Avg Runs: {value}<br>Matches: {matches}")
            elif metric == 'wickets':
                value = round(team_venue_data['wickets'] / matches, 1)  # Average wickets per match
                hover_row.append(f"{team} at {venue}:<br>Avg Wickets: {value}<br>Matches: {matches}")
            elif metric == 'wins':
                value = round(team_venue_data['wins'] / matches * 100, 1)  # Win percentage
                hover_row.append(f"{team} at {venue}:<br>Win %: {value}%<br>Wins: {team_venue_data['wins']}<br>Matches: {matches}")
            else:
                value = None
                hover_row.append(f"{team} at {venue}:<br>No data")
            
            z_row.append(value)
        
        z_matrix.append(z_row)
        hover_texts.append(hover_row)
    
    # Create heatmap
    metric_titles = {
        'runs': 'Average Runs per Match',
        'wickets': 'Average Wickets per Match',
        'wins': 'Win Percentage (%)'
    }
    
    colorscale = [
        [0, 'rgb(247, 247, 247)'],  # Light gray for low values
        [0.5, 'rgb(254, 178, 76)'],  # Orange for middle values
        [1, 'rgb(217, 95, 2)']  # Dark orange for high values
    ]
    
    if metric == 'wins':
        colorscale = [
            [0, 'rgb(247, 247, 247)'],  # Light gray for low values
            [0.5, 'rgb(145, 207, 96)'],  # Light green for middle values
            [1, 'rgb(26, 152, 80)']  # Dark green for high values
        ]
    
    fig = go.Figure(data=go.Heatmap(
        z=z_matrix,
        x=top_venues,
        y=teams,
        colorscale=colorscale,
        showscale=True,
        hoverongaps=False,
        text=hover_texts,
        hoverinfo='text',
    ))
    
    fig.update_layout(
        title={
            'text': f"Team Performance by Venue: {metric_titles.get(metric, 'Performance')}",
            'y': 0.95,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top'
        },
        xaxis=dict(
            title='Venue',
            tickangle=45
        ),
        yaxis=dict(
            title='Team'
        ),
        height=max(400, 200 + len(teams) * 25),
        width=max(800, 400 + len(top_venues) * 60),
        margin=dict(l=50, r=50, t=80, b=100)
    )
    
    return fig