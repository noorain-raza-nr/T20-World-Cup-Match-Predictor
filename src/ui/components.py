"""
UI Components Module

This module contains reusable Streamlit UI components for the T20 Cricket Predictor application.
These components can be imported and used in the main application or other UI modules.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from src.utils.helpers import (
    create_win_probability_chart, create_team_performance_trend,
    create_head_to_head_stats, create_feature_importance_chart,
    create_team_stats_radar, create_player_performance_chart,
    create_player_stats_comparison, create_player_form_trend,
    create_player_prediction_chart, create_player_contribution_chart,
    create_matchup_analysis_chart, create_tournament_bracket,
    create_tournament_standings_table, create_team_radar_chart,
    create_venue_heatmap
)

def header(title, subtitle=None):
    """
    Display a styled header with optional subtitle.
    
    Args:
        title: Main title text
        subtitle: Optional subtitle text
    """
    st.markdown(f"<h1 style='text-align: center;'>{title}</h1>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<h3 style='text-align: center;'>{subtitle}</h3>", unsafe_allow_html=True)
    st.write("---")

def team_selector(label, teams, default_index=0, key=None):
    """
    Create a team selection dropdown.
    
    Args:
        label: Label for the selector
        teams: List of team names
        default_index: Default selected index
        key: Unique key for the widget
        
    Returns:
        Selected team name
    """
    return st.selectbox(label, teams, index=default_index, key=key)

def match_predictor_ui(teams, predictor):
    """
    Display match prediction interface.
    
    Args:
        teams: List of team names
        predictor: MatchPredictor instance
    """
    # Layout
    col1, col2 = st.columns(2)
    
    with col1:
        team1 = team_selector("Select Team 1", teams, key="team1_select")
    
    with col2:
        # Filter to not include first team
        team2_options = [team for team in teams if team != team1]
        team2 = team_selector("Select Team 2", team2_options, key="team2_select")
    
    # Venue selection
    venues = ["Neutral Venue", "Home (Team 1)", "Away (Team 2)"]
    venue = st.selectbox("Select Venue", venues, key="venue_select")
    
    # Prediction button
    if st.button("Predict Match Outcome", key="predict_button"):
        with st.spinner("Analyzing match data and predicting outcome..."):
            # Convert venue selection to format expected by the predictor
            venue_param = None if venue == "Neutral Venue" else (
                team1 if venue == "Home (Team 1)" else team2
            )
            
            # Get prediction
            prediction = predictor.predict_match(team1, team2, venue=venue_param)
            
            # Display success message and results
            st.success("Match prediction complete!")
            st.subheader("Match Prediction")
            
            # Win probability
            prob_team1 = prediction["win_probability"]
            prob_team2 = 100 - prob_team1
            
            # Create columns for probabilities
            prob_col1, prob_col2 = st.columns(2)
            
            with prob_col1:
                st.metric(f"{team1} Win Probability", f"{prob_team1:.1f}%")
                
            with prob_col2:
                st.metric(f"{team2} Win Probability", f"{prob_team2:.1f}%")
            
            # Visualization
            st.write("### Win Probability Visualization")
            win_prob_chart = create_win_probability_chart(team1, team2, prob_team1, prob_team2)
            st.plotly_chart(win_prob_chart, use_container_width=True)
            
            # Team comparison
            st.write("### Team Comparison")
            col_stats1, col_stats2 = st.columns(2)
            
            with col_stats1:
                st.write(f"#### {team1} Recent Form")
                team1_stats = predictor._get_team_stats(team1)
                team1_form_chart = create_team_performance_trend(team1, team1_stats)
                st.plotly_chart(team1_form_chart, use_container_width=True)
                
            with col_stats2:
                st.write(f"#### {team2} Recent Form")
                team2_stats = predictor._get_team_stats(team2)
                team2_form_chart = create_team_performance_trend(team2, team2_stats)
                st.plotly_chart(team2_form_chart, use_container_width=True)
                
            # Head-to-head analysis
            st.write("### Head-to-Head Analysis")
            h2h_analysis = predictor.get_head_to_head_analysis(team1, team2)
            h2h_chart = create_head_to_head_stats(team1, team2, h2h_analysis)
            st.plotly_chart(h2h_chart, use_container_width=True)
            
            # Feature importance
            st.write("### Prediction Factors")
            feature_chart = create_feature_importance_chart(predictor.get_feature_importance())
            st.plotly_chart(feature_chart, use_container_width=True)
            
            # Team stats radar chart
            st.write("### Team Statistics Comparison")
            radar_chart = create_team_stats_radar(team1, team2, team1_stats, team2_stats)
            st.plotly_chart(radar_chart, use_container_width=True)

def tournament_simulator_ui(teams, tournament_simulator):
    """
    Display tournament simulation interface.
    
    Args:
        teams: List of team names
        tournament_simulator: TournamentSimulator instance
    """
    st.write("## Tournament Structure")
    
    # Tournament type selection
    tournament_types = ["World Cup", "IPL", "Champions Trophy", "Custom"]
    tournament_type = st.selectbox("Select Tournament Type", tournament_types, key="tournament_type")
    
    if tournament_type == "Custom":
        st.write("### Custom Tournament Setup")
        
        # Number of teams
        num_teams = st.slider("Number of Teams", min_value=4, max_value=16, value=8, step=2)
        
        # Team selection
        selected_teams = []
        num_cols = 2  # Number of columns for team selection
        cols = st.columns(num_cols)
        
        for i in range(num_teams):
            with cols[i % num_cols]:
                team = st.selectbox(f"Team {i+1}", [t for t in teams if t not in selected_teams], key=f"team_{i}")
                selected_teams.append(team)
        
        # Number of groups
        has_groups = st.checkbox("Group Stage", value=True, key="tournament_group_stage")
        num_groups = 0
        
        if has_groups:
            num_groups = st.slider("Number of Groups", min_value=1, max_value=4, value=2)
        
        # Configure tournament
        if st.button("Configure Tournament"):
            tournament_data = {
                "teams": selected_teams,
                "num_groups": num_groups,
                "has_group_stage": has_groups,
                "knockout_teams": 4 if num_teams > 4 else num_teams
            }
            
            # Set up tournament
            tournament_simulator.customize_tournament(tournament_data)
            st.session_state.tournament_configured = True
            st.success("Tournament configured successfully!")
    else:
        # Set up predefined tournament type
        if st.button("Configure Tournament"):
            if tournament_type == "World Cup":
                tournament_simulator.setup_tournament("world_cup")
            elif tournament_type == "IPL":
                tournament_simulator.setup_tournament("ipl")
            elif tournament_type == "Champions Trophy":
                tournament_simulator.setup_tournament("champions_trophy")
            
            st.session_state.tournament_configured = True
            st.success(f"{tournament_type} tournament configured successfully!")
    
    # Simulation section
    st.write("## Run Simulation")
    
    if st.session_state.get("tournament_configured", False):
        if st.button("Simulate Tournament"):
            with st.spinner("Simulating tournament matches..."):
                # Run simulation
                st.info("Running simulations based on historical performance data...")
                if tournament_simulator.get_tournament_structure().get("has_group_stage", False):
                    group_results = tournament_simulator.simulate_group_stage()
                    st.write("### Group Stage Results")
                    
                    # Display group results
                    for group_name, matches in group_results.items():
                        st.write(f"#### {group_name}")
                        
                        # Create a DataFrame for easier display
                        matches_data = []
                        for match in matches:
                            matches_data.append({
                                "Team 1": match["team1"],
                                "Team 2": match["team2"],
                                "Winner": match["winner"],
                                "Win Probability": f"{match['win_probability']:.1f}%"
                            })
                        
                        st.dataframe(pd.DataFrame(matches_data))
                    
                    # Display standings
                    st.write("### Group Standings")
                    standings = tournament_simulator._calculate_group_standings(group_results)
                    
                    for group_name, teams in standings.items():
                        st.write(f"#### {group_name}")
                        
                        # Create standings table
                        standings_table = create_tournament_standings_table(teams)
                        st.plotly_chart(standings_table, use_container_width=True)
                    
                    # Get qualified teams
                    qualified_teams = tournament_simulator._get_qualified_teams_from_groups()
                    st.write(f"### Qualified Teams: {', '.join(qualified_teams)}")
                
                elif tournament_simulator.get_tournament_structure().get("is_league", False):
                    # Simulate league phase for formats like IPL
                    league_results = tournament_simulator.simulate_league_phase()
                    
                    st.write("### League Phase Results")
                    
                    # Display league matches
                    matches_data = []
                    for match in league_results["matches"]:
                        matches_data.append({
                            "Team 1": match["team1"],
                            "Team 2": match["team2"],
                            "Winner": match["winner"],
                            "Win Probability": f"{match['win_probability']:.1f}%"
                        })
                    
                    st.dataframe(pd.DataFrame(matches_data))
                    
                    # Display standings
                    st.write("### League Standings")
                    standings_table = create_tournament_standings_table(league_results["standings"])
                    st.plotly_chart(standings_table, use_container_width=True)
                    
                    # Get qualified teams
                    qualified_teams = tournament_simulator._get_qualified_teams_from_league()
                    st.write(f"### Qualified Teams for Playoffs: {', '.join(qualified_teams)}")
                
                # Simulate knockout stage
                knockout_results = tournament_simulator.simulate_knockout_stage()
                
                st.write("### Knockout Stage Results")
                
                # Display knockout matches
                for stage, matches in knockout_results.items():
                    st.write(f"#### {stage}")
                    
                    matches_data = []
                    for match in matches:
                        matches_data.append({
                            "Team 1": match["team1"],
                            "Team 2": match["team2"],
                            "Winner": match["winner"],
                            "Win Probability": f"{match['win_probability']:.1f}%"
                        })
                    
                    st.dataframe(pd.DataFrame(matches_data))
                
                # Display the winner
                winner = tournament_simulator.get_tournament_winner()
                st.success(f"### 🏆 Tournament Winner: {winner}")
                
                # Display tournament bracket
                st.write("### Tournament Bracket")
                bracket = create_tournament_bracket(tournament_simulator.get_complete_simulation_results())
                st.plotly_chart(bracket, use_container_width=True)
    else:
        st.info("Please configure the tournament first.")

def player_analytics_ui(player_analytics):
    """
    Display player analytics interface.
    
    Args:
        player_analytics: PlayerAnalytics instance
    """
    # Access the players DataFrame
    players_df = player_analytics.players_df
    
    # Get unique teams
    teams = sorted(players_df['team'].unique().tolist())
    
    # Create tabs for different analytics
    tab1, tab2, tab3 = st.tabs(["Player Stats", "Team Analysis", "Player Comparison"])
    
    with tab1:
        st.write("## Player Statistics")
        
        # Team filter
        selected_team = st.selectbox("Select Team", ["All Teams"] + teams, key="team_select")
        
        # Role filter
        roles = ["All Roles", "Batsman", "Bowler", "All-rounder", "Wicketkeeper"]
        selected_role = st.selectbox("Select Role", roles, key="role_select")
        
        # Filter players by team and role
        filtered_df = players_df
        
        if selected_team != "All Teams":
            filtered_df = filtered_df[filtered_df['team'] == selected_team]
        
        if selected_role != "All Roles":
            filtered_df = filtered_df[filtered_df['role'] == selected_role.lower()]
        
        # Get player list
        player_names = sorted(filtered_df['player_name'].unique().tolist())
        
        if player_names:
            selected_player = st.selectbox("Select Player", player_names, key="player_select")
            
            if st.button("Show Player Statistics", key="show_player_stats"):
                with st.spinner("Loading player statistics and performance data..."):
                    # Get player statistics
                    player_stats = player_analytics.get_player_stats(selected_player)
                    
                    if player_stats:
                        st.success("Player statistics loaded successfully!")
                        # Create columns for player info
                        col1, col2 = st.columns([1, 2])
                        
                        with col1:
                            st.write(f"### {player_stats['name']}")
                            st.write(f"**Team:** {player_stats['team']}")
                            st.write(f"**Role:** {player_stats['role'].capitalize()}")
                            st.write(f"**Matches:** {player_stats['matches']}")
                            
                            # Display player impact score
                            impact_score = player_analytics.get_player_impact_score(selected_player)
                            st.metric("Impact Score", f"{impact_score:.1f}/10")
                        
                        with col2:
                            # Create performance chart based on role
                            performance_chart = create_player_performance_chart(player_stats)
                            st.plotly_chart(performance_chart, use_container_width=True)
                        
                        # Create separate sections for batting and bowling stats
                    if player_stats['role'] in ['batsman', 'all-rounder', 'wicketkeeper']:
                        st.write("### Batting Statistics")
                        col_bat1, col_bat2, col_bat3 = st.columns(3)
                        
                        with col_bat1:
                            st.metric("Runs", player_stats['batting_runs'])
                            st.metric("Strike Rate", player_stats['batting_strike_rate'])
                        
                        with col_bat2:
                            st.metric("Average", player_stats['batting_average'])
                            st.metric("50s/100s", f"{player_stats.get('fifties', 0)}/{player_stats.get('hundreds', 0)}")
                        
                        with col_bat3:
                            st.metric("Boundaries", player_stats.get('boundaries', 0))
                            st.metric("Dot Ball %", f"{player_stats.get('dot_ball_percentage', 0):.1f}%")
                        
                        # Form trend
                        st.write("#### Batting Form")
                        form_chart = create_player_form_trend(selected_player, 'batting', player_analytics)
                        st.plotly_chart(form_chart, use_container_width=True)
                    
                    if player_stats['role'] in ['bowler', 'all-rounder']:
                        st.write("### Bowling Statistics")
                        col_bowl1, col_bowl2, col_bowl3 = st.columns(3)
                        
                        with col_bowl1:
                            st.metric("Wickets", player_stats['bowling_wickets'])
                            st.metric("Economy", player_stats['bowling_economy'])
                        
                        with col_bowl2:
                            st.metric("Average", player_stats['bowling_average'])
                            st.metric("Strike Rate", player_stats['bowling_strike_rate'])
                        
                        with col_bowl3:
                            st.metric("Dot Ball %", f"{player_stats.get('bowling_dot_percentage', 0):.1f}%")
                            st.metric("Maidens", player_stats.get('maidens', 0))
                        
                        # Form trend
                        st.write("#### Bowling Form")
                        form_chart = create_player_form_trend(selected_player, 'bowling', player_analytics)
                        st.plotly_chart(form_chart, use_container_width=True)
                    
                    # Performance prediction
                    st.write("### Performance Prediction")
                    opposition_teams = [team for team in teams if team != player_stats['team']]
                    selected_opposition = st.selectbox("Select Opposition", opposition_teams, key="opposition_select")
                    
                    venues = ["Neutral", "Home", "Away"]
                    selected_venue = st.selectbox("Select Venue", venues, key="venue_select_prediction")
                    
                    if st.button("Predict Performance", key="predict_performance"):
                        with st.spinner("Analyzing player data and generating performance prediction..."):
                            # Get performance prediction
                            prediction = player_analytics.predict_player_performance(
                                selected_player, 
                                opposition=selected_opposition,
                                venue=selected_venue.lower()
                            )
                            
                            # Display prediction
                            st.success("Analysis complete!")
                            st.write(f"#### Predicted Performance vs {selected_opposition}")
                            
                            # Create prediction chart
                            prediction_chart = create_player_prediction_chart(prediction, player_stats.get('role', 'all-rounder'))
                            st.plotly_chart(prediction_chart, use_container_width=True)
                        else:
                            st.error(f"No data available for player: {selected_player}")
        else:
            st.warning("No players found with the selected filters.")
    
    with tab2:
        st.write("## Team Player Analysis")
        
        # Team selection
        team_for_analysis = st.selectbox("Select Team for Analysis", teams, key="team_analysis")
        
        if st.button("Analyze Team", key="analyze_team"):
            with st.spinner("Analyzing team composition and player contributions..."):
                # Get player contribution analysis
                contribution_analysis = player_analytics.get_player_contribution_analysis(team_for_analysis)
                
                if contribution_analysis:
                    st.success("Team analysis complete!")
                    st.write(f"### {team_for_analysis} Player Contributions")
                
                # Create contribution chart
                contribution_chart = create_player_contribution_chart(contribution_analysis)
                st.plotly_chart(contribution_chart, use_container_width=True)
                
                # Display key players
                st.write("### Key Players")
                key_players = contribution_analysis['key_players']
                
                for role, players in key_players.items():
                    st.write(f"#### Top {role.capitalize()}s")
                    players_df = pd.DataFrame(players)
                    st.dataframe(players_df)
                
                # Team balance analysis
                st.write("### Team Balance")
                team_balance = create_team_radar_chart(contribution_analysis['team_balance'])
                st.plotly_chart(team_balance, use_container_width=True)
        else:
            st.error(f"Unable to analyze team: {team_for_analysis}")
    
    with tab3:
        st.write("## Player Comparison")
        
        # Create columns for player selection
        col1, col2 = st.columns(2)
        
        with col1:
            # Team filter for player 1
            team1 = st.selectbox("Select Team 1", teams, key="team1_compare")
            
            # Get players from team 1
            team1_players = sorted(players_df[players_df['team'] == team1]['player_name'].unique().tolist())
            player1 = st.selectbox("Select Player 1", team1_players, key="player1_compare")
        
        with col2:
            # Team filter for player 2
            team2 = st.selectbox("Select Team 2", teams, key="team2_compare")
            
            # Get players from team 2
            team2_players = sorted(players_df[players_df['team'] == team2]['player_name'].unique().tolist())
            player2 = st.selectbox("Select Player 2", team2_players, key="player2_compare")
        
        if st.button("Compare Players", key="compare_players"):
            with st.spinner("Analyzing player statistics and generating comparison..."):
                # Get player statistics
                player1_stats = player_analytics.get_player_stats(player1)
                player2_stats = player_analytics.get_player_stats(player2)
                
                if player1_stats and player2_stats:
                    st.success("Player comparison complete!")
                    st.write(f"### {player1} vs {player2}")
                    
                    # Check if roles are compatible for comparison
                    if player1_stats['role'] == player2_stats['role']:
                        # Create comparison chart
                        comparison_chart = create_player_stats_comparison(player1_stats, player2_stats)
                        st.plotly_chart(comparison_chart, use_container_width=True)
                        
                        # Display detailed comparison
                        st.write("### Detailed Statistics Comparison")
                        
                        if player1_stats['role'] in ['batsman', 'all-rounder', 'wicketkeeper']:
                            st.write("#### Batting")
                            
                            batting_metrics = [
                                "batting_runs", "batting_average", "batting_strike_rate", 
                                "fifties", "hundreds", "boundaries", "dot_ball_percentage"
                            ]
                            
                            batting_data = []
                            for metric in batting_metrics:
                                if metric in player1_stats and metric in player2_stats:
                                    batting_data.append({
                                        "Metric": metric.replace("_", " ").title(),
                                        player1: player1_stats.get(metric, 0),
                                        player2: player2_stats.get(metric, 0)
                                    })
                            
                            st.dataframe(pd.DataFrame(batting_data))
                        
                        if player1_stats['role'] in ['bowler', 'all-rounder']:
                            st.write("#### Bowling")
                            
                            bowling_metrics = [
                                "bowling_wickets", "bowling_average", "bowling_economy",
                                "bowling_strike_rate", "bowling_dot_percentage", "maidens"
                            ]
                            
                            bowling_data = []
                            for metric in bowling_metrics:
                                if metric in player1_stats and metric in player2_stats:
                                    bowling_data.append({
                                        "Metric": metric.replace("_", " ").title(),
                                        player1: player1_stats.get(metric, 0),
                                        player2: player2_stats.get(metric, 0)
                                    })
                            
                            st.dataframe(pd.DataFrame(bowling_data))
                        
                        # Impact score comparison
                        st.write("#### Impact Score Comparison")
                        impact1 = player_analytics.get_player_impact_score(player1)
                        impact2 = player_analytics.get_player_impact_score(player2)
                        
                        impact_col1, impact_col2 = st.columns(2)
                        
                        with impact_col1:
                            st.metric(f"{player1} Impact", f"{impact1:.1f}/10")
                        
                        with impact_col2:
                            st.metric(f"{player2} Impact", f"{impact2:.1f}/10")
                        
                        # Key matchup analysis
                        if team1 != team2:
                            st.write("### Key Matchup Analysis")
                            # This would be a simulated head-to-head analysis
                            matchup_chart = create_matchup_analysis_chart(player1, player2)
                            st.plotly_chart(matchup_chart, use_container_width=True)
                    else:
                        st.warning(f"Players have different roles: {player1_stats['role']} vs {player2_stats['role']}. Some comparisons may not be relevant.")
                        
                        # Show limited comparison for different roles
                        st.write("### Common Statistics Comparison")
                        
                        common_metrics = [
                            "matches", "innings"
                        ]
                        
                        common_data = []
                        for metric in common_metrics:
                            if metric in player1_stats and metric in player2_stats:
                                common_data.append({
                                    "Metric": metric.replace("_", " ").title(),
                                    player1: player1_stats.get(metric, 0),
                                    player2: player2_stats.get(metric, 0)
                                })
                        
                        st.dataframe(pd.DataFrame(common_data))
                else:
                    if not player1_stats:
                        st.error(f"No data available for player: {player1}")
                    if not player2_stats:
                        st.error(f"No data available for player: {player2}")

def stats_dashboard_ui(predictor, matches_df):
    """
    Display statistics dashboard interface.
    
    Args:
        predictor: MatchPredictor instance
        matches_df: DataFrame with match data
    """
    st.write("## Statistics Dashboard")
    
    # Create tabs for different types of statistics
    tab1, tab2, tab3 = st.tabs(["Team Statistics", "Match Statistics", "Venue Analysis"])
    
    with tab1:
        st.write("### Team Performance Statistics")
        
        # Get all teams
        teams = sorted(matches_df['team1'].unique().tolist())
        
        # Team selection
        selected_team = st.selectbox("Select Team", teams, key="team_stats")
        
        if st.button("Show Team Statistics", key="show_team_stats"):
            with st.spinner("Analyzing team performance data..."):
                # Get team statistics
                team_stats = predictor._get_team_stats(selected_team)
                
                if team_stats:
                    st.success("Team analysis complete!")
                    # Overall performance
                    st.write(f"#### {selected_team} Overall Performance")
                
                stats_col1, stats_col2, stats_col3 = st.columns(3)
                
                with stats_col1:
                    st.metric("Matches", team_stats.get('matches', 0))
                    st.metric("Win %", f"{team_stats.get('win_percentage', 0):.1f}%")
                
                with stats_col2:
                    st.metric("Batting Avg", team_stats.get('batting_average', 0))
                    st.metric("Bowling Avg", team_stats.get('bowling_average', 0))
                
                with stats_col3:
                    st.metric("Recent Form", f"{team_stats.get('recent_form', 0):.1f}/10")
                    st.metric("Home Advantage", f"{team_stats.get('home_advantage', 0):.2f}")
                
                # Performance trend
                st.write("#### Performance Trend")
                trend_chart = create_team_performance_trend(selected_team, team_stats)
                st.plotly_chart(trend_chart, use_container_width=True)
                
                # Team strengths and weaknesses
                st.write("#### Team Strengths and Weaknesses")
                radar_chart = create_team_stats_radar(selected_team, None, team_stats, None)
                st.plotly_chart(radar_chart, use_container_width=True)
                
                # Head-to-head performance
                st.write("#### Head-to-Head Performance")
                
                # Get all opponents
                opponents = [team for team in teams if team != selected_team]
                
                # Create head-to-head record
                h2h_data = []
                for opponent in opponents:
                    h2h = predictor.get_head_to_head_analysis(selected_team, opponent)
                    if h2h:
                        win_percentage = h2h.get('wins', 0) / max(h2h.get('matches', 1), 1) * 100
                        h2h_data.append({
                            "Opponent": opponent,
                            "Matches": h2h.get('matches', 0),
                            "Wins": h2h.get('wins', 0),
                            "Losses": h2h.get('losses', 0),
                            "Win %": f"{win_percentage:.1f}%"
                        })
                
                st.dataframe(pd.DataFrame(h2h_data))
        else:
            st.error(f"No statistics available for team: {selected_team}")
    
    with tab2:
        st.write("### Match Statistics")
        
        # Analyze match data
        if not matches_df.empty:
            # Match count over time
            st.write("#### Matches Over Time")
            
            # Ensure date column is datetime
            if 'date' in matches_df.columns:
                matches_df['date'] = pd.to_datetime(matches_df['date'])
                
                # Group by year and month
                matches_by_time = matches_df.groupby(pd.Grouper(key='date', freq='M')).size().reset_index(name='matches')
                
                # Create time series chart
                fig = px.line(matches_by_time, x='date', y='matches', title='T20 Matches Over Time')
                st.plotly_chart(fig, use_container_width=True)
            
            # Win statistics by batting first/second
            st.write("#### Win Statistics by Innings")
            
            if 'batting_first' in matches_df.columns and 'winner' in matches_df.columns:
                batting_first_wins = matches_df[matches_df['batting_first'] == matches_df['winner']].shape[0]
                batting_second_wins = matches_df[(matches_df['batting_first'] != matches_df['winner']) & (matches_df['winner'].notna())].shape[0]
                
                # Create pie chart
                innings_data = pd.DataFrame({
                    'Batting': ['Batting First', 'Batting Second'],
                    'Wins': [batting_first_wins, batting_second_wins]
                })
                
                fig = px.pie(innings_data, names='Batting', values='Wins', 
                             title='Wins by Batting First vs. Second',
                             color='Batting', 
                             color_discrete_map={'Batting First': 'royalblue', 'Batting Second': 'darkblue'})
                st.plotly_chart(fig, use_container_width=True)
            
            # Runs distribution
            st.write("#### Runs Distribution")
            
            if 'runs' in matches_df.columns:
                fig = px.histogram(matches_df, x='runs', nbins=20, title='Distribution of Team Scores')
                st.plotly_chart(fig, use_container_width=True)
            
            # Wickets distribution
            st.write("#### Wickets Distribution")
            
            if 'wickets' in matches_df.columns:
                fig = px.histogram(matches_df, x='wickets', nbins=10, title='Distribution of Wickets')
                st.plotly_chart(fig, use_container_width=True)
            
            # Team performance comparison
            st.write("#### Team Performance Comparison")
            
            if 'team1' in matches_df.columns and 'team2' in matches_df.columns and 'winner' in matches_df.columns:
                # Get all teams
                all_teams = sorted(list(set(matches_df['team1'].unique()) | set(matches_df['team2'].unique())))
                
                # Calculate win counts
                team_wins = {}
                team_matches = {}
                
                for team in all_teams:
                    # Count matches
                    team_matches[team] = matches_df[(matches_df['team1'] == team) | (matches_df['team2'] == team)].shape[0]
                    
                    # Count wins
                    team_wins[team] = matches_df[matches_df['winner'] == team].shape[0]
                
                # Create DataFrame
                team_performance = pd.DataFrame({
                    'Team': list(team_matches.keys()),
                    'Matches': list(team_matches.values()),
                    'Wins': list(team_wins.values())
                })
                
                # Calculate win percentage
                team_performance['Win Percentage'] = team_performance['Wins'] / team_performance['Matches'] * 100
                
                # Sort by win percentage
                team_performance = team_performance.sort_values('Win Percentage', ascending=False)
                
                # Create bar chart
                fig = px.bar(team_performance, x='Team', y='Win Percentage', 
                             title='Team Win Percentage',
                             color='Win Percentage',
                             color_continuous_scale='Blues')
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No match data available for analysis.")
    
    with tab3:
        st.write("### Venue Analysis")
        
        # Check if venue data is available
        if 'venue' in matches_df.columns:
            # Get all venues
            venues = sorted(matches_df['venue'].dropna().unique().tolist())
            
            if venues:
                # Venue selector
                selected_venue = st.selectbox("Select Venue", venues, key="venue_analysis")
                
                if st.button("Analyze Venue", key="analyze_venue"):
                    with st.spinner("Analyzing venue statistics and performance trends..."):
                        # Filter matches by venue
                        venue_matches = matches_df[matches_df['venue'] == selected_venue]
                        
                        if not venue_matches.empty:
                            st.success("Venue analysis complete!")
                            st.write(f"#### Statistics for {selected_venue}")
                        
                        # Basic venue statistics
                        stat_col1, stat_col2, stat_col3 = st.columns(3)
                        
                        with stat_col1:
                            st.metric("Total Matches", venue_matches.shape[0])
                        
                        if 'batting_first' in venue_matches.columns and 'winner' in venue_matches.columns:
                            batting_first_wins = venue_matches[venue_matches['batting_first'] == venue_matches['winner']].shape[0]
                            batting_second_wins = venue_matches[(venue_matches['batting_first'] != venue_matches['winner']) & (venue_matches['winner'].notna())].shape[0]
                            
                            with stat_col2:
                                win_pct = batting_first_wins / max(batting_first_wins + batting_second_wins, 1) * 100
                                st.metric("Batting First Win %", f"{win_pct:.1f}%")
                            
                            with stat_col3:
                                win_pct = batting_second_wins / max(batting_first_wins + batting_second_wins, 1) * 100
                                st.metric("Batting Second Win %", f"{win_pct:.1f}%")
                        
                        # Average scores
                        st.write("#### Average Scores at Venue")
                        
                        if 'runs' in venue_matches.columns and 'innings' in venue_matches.columns:
                            # Group by innings
                            innings_scores = venue_matches.groupby('innings')['runs'].mean().reset_index()
                            
                            # Create bar chart
                            fig = px.bar(innings_scores, x='innings', y='runs', 
                                         title='Average Scores by Innings',
                                         labels={'runs': 'Average Runs', 'innings': 'Innings'},
                                         color='innings')
                            st.plotly_chart(fig, use_container_width=True)
                        
                        # Team performance at venue
                        st.write("#### Team Performance at Venue")
                        
                        if 'team1' in venue_matches.columns and 'team2' in venue_matches.columns and 'winner' in venue_matches.columns:
                            # Get all teams that played at this venue
                            venue_teams = sorted(list(set(venue_matches['team1'].unique()) | set(venue_matches['team2'].unique())))
                            
                            # Calculate win counts
                            team_venue_wins = {}
                            team_venue_matches = {}
                            
                            for team in venue_teams:
                                # Count matches
                                team_venue_matches[team] = venue_matches[(venue_matches['team1'] == team) | (venue_matches['team2'] == team)].shape[0]
                                
                                # Count wins
                                team_venue_wins[team] = venue_matches[venue_matches['winner'] == team].shape[0]
                            
                            # Create DataFrame
                            team_venue_performance = pd.DataFrame({
                                'Team': list(team_venue_matches.keys()),
                                'Matches': list(team_venue_matches.values()),
                                'Wins': list(team_venue_wins.values())
                            })
                            
                            # Calculate win percentage
                            team_venue_performance['Win Percentage'] = team_venue_performance['Wins'] / team_venue_performance['Matches'] * 100
                            
                            # Sort by win percentage
                            team_venue_performance = team_venue_performance.sort_values('Win Percentage', ascending=False)
                            
                            # Create bar chart
                            fig = px.bar(team_venue_performance, x='Team', y='Win Percentage', 
                                         title=f'Team Win Percentage at {selected_venue}',
                                         color='Win Percentage',
                                         color_continuous_scale='Blues')
                            st.plotly_chart(fig, use_container_width=True)
                        
                        # Venue heatmap (if the data is available)
                        st.write("#### Venue Analysis Heatmap")
                        
                        if 'runs' in venue_matches.columns and 'wickets' in venue_matches.columns:
                            venue_heatmap = create_venue_heatmap(selected_venue, venue_matches)
                            st.plotly_chart(venue_heatmap, use_container_width=True)
                else:
                    st.error(f"No data available for venue: {selected_venue}")
            else:
                st.warning("No venue data available for analysis.")
        else:
            st.warning("Venue information is not available in the match data.")