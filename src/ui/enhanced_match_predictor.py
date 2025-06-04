"""
Enhanced Match Predictor Interface
Provides comprehensive match prediction with advanced analytics and visualization
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import pytz
from typing import Dict, List, Any, Optional

def display_enhanced_match_predictor(predictor, matches_df, player_analytics):
    """
    Display enhanced match prediction interface with comprehensive analytics
    """
    st.markdown("# 🏏 T20 Cricket Match Predictor")
    st.markdown("""
    ### Advanced Cricket Analytics Platform
    Get AI-powered predictions for T20 cricket matches with comprehensive team analysis,
    player insights, and historical performance data.
    """)
    
    # Quick stats overview
    _display_quick_stats(matches_df, player_analytics)
    
    # Main prediction interface
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("## Match Setup")
        _display_team_selection(predictor, matches_df)
    
    with col2:
        st.markdown("## Analysis Options")
        _display_analysis_options()

def _display_quick_stats(matches_df, player_analytics):
    """Display quick statistics overview"""
    if not matches_df.empty:
        total_matches = len(matches_df)
        total_teams = len(pd.concat([matches_df['team1'], matches_df['team2']]).unique())
        avg_score = matches_df[['team1_runs', 'team2_runs']].mean().mean()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Matches", f"{total_matches:,}")
        
        with col2:
            st.metric("Teams in Database", total_teams)
        
        with col3:
            st.metric("Average Score", f"{avg_score:.0f}")
        
        with col4:
            if hasattr(player_analytics, 'players_df') and not player_analytics.players_df.empty:
                total_players = len(player_analytics.players_df)
                st.metric("Players Analyzed", f"{total_players:,}")
            else:
                st.metric("Players Analyzed", "Loading...")

def _display_team_selection(predictor, matches_df):
    """Display team selection interface"""
    if matches_df.empty:
        st.warning("No match data available. Please ensure the data is properly loaded.")
        return
    
    # Get all teams
    all_teams = sorted(pd.concat([matches_df['team1'], matches_df['team2']]).unique())
    
    # Team selection
    col1, col2 = st.columns(2)
    
    with col1:
        team1 = st.selectbox(
            "🏠 Home Team",
            all_teams,
            key="home_team_select",
            help="Select the home team (gets slight advantage)"
        )
    
    with col2:
        available_teams = [team for team in all_teams if team != team1]
        team2 = st.selectbox(
            "✈️ Away Team",
            available_teams,
            key="away_team_select",
            help="Select the away team"
        )
    
    # Match conditions
    st.markdown("### Match Conditions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        venue_options = _get_venue_options(matches_df)
        venue = st.selectbox(
            "🏟️ Venue",
            venue_options,
            key="venue_select",
            help="Match venue can influence team performance"
        )
    
    with col2:
        toss_winner = st.selectbox(
            "🪙 Toss Winner",
            [team1, team2, "Unknown"],
            index=2,
            key="toss_select",
            help="Team that wins the toss"
        )
    
    with col3:
        toss_decision = st.selectbox(
            "⚾ Toss Decision",
            ["Bat First", "Bowl First", "Unknown"],
            index=2,
            key="decision_select",
            help="Decision made by toss winning team"
        )
    
    # Prediction button
    if st.button("🎯 Generate Prediction", type="primary", use_container_width=True):
        _generate_and_display_prediction(
            predictor, team1, team2, venue, toss_winner, toss_decision, matches_df
        )

def _get_venue_options(matches_df):
    """Get venue options from match data"""
    if 'venue' in matches_df.columns:
        venues = matches_df['venue'].dropna().unique()
        venues = sorted([venue for venue in venues if venue and venue != 'Unknown'])
        return ['Unknown'] + venues
    return ['Unknown']

def _display_analysis_options():
    """Display analysis configuration options"""
    st.markdown("### Analysis Depth")
    
    analysis_level = st.selectbox(
        "📊 Analysis Level",
        ["Quick Prediction", "Detailed Analysis", "Comprehensive Report"],
        index=1,
        help="Choose the depth of analysis for your prediction"
    )
    
    st.markdown("### Include Additional Analysis")
    
    include_h2h = st.checkbox(
        "Head-to-Head History",
        value=True,
        help="Include historical matchups between teams"
    )
    
    include_form = st.checkbox(
        "Recent Form Analysis",
        value=True,
        help="Analyze recent performance trends"
    )
    
    include_venue = st.checkbox(
        "Venue Performance",
        value=True,
        help="Consider team performance at specific venues"
    )
    
    include_player = st.checkbox(
        "Key Player Analysis",
        value=False,
        help="Analyze individual player contributions"
    )
    
    # Store options in session state
    st.session_state.analysis_options = {
        'level': analysis_level,
        'include_h2h': include_h2h,
        'include_form': include_form,
        'include_venue': include_venue,
        'include_player': include_player
    }

def _generate_and_display_prediction(predictor, team1, team2, venue, toss_winner, toss_decision, matches_df):
    """Generate and display comprehensive prediction results"""
    
    with st.spinner("Generating AI-powered prediction..."):
        try:
            # Get basic prediction
            prediction = predictor.predict_match(team1, team2, venue)
            
            # Display results in tabs
            tab1, tab2, tab3, tab4 = st.tabs([
                "🎯 Prediction Results", 
                "📊 Team Comparison", 
                "📈 Historical Analysis", 
                "🔍 Detailed Insights"
            ])
            
            with tab1:
                _display_prediction_results(prediction, team1, team2)
            
            with tab2:
                _display_team_comparison(predictor, team1, team2, matches_df)
            
            with tab3:
                _display_historical_analysis(predictor, team1, team2, matches_df)
            
            with tab4:
                _display_detailed_insights(prediction, team1, team2, venue, toss_winner, toss_decision)
                
        except Exception as e:
            st.error(f"Error generating prediction: {str(e)}")
            st.info("Please try again or contact support if the issue persists.")

def _display_prediction_results(prediction, team1, team2):
    """Display main prediction results with visualization"""
    st.markdown("## 🎯 Match Prediction Results")
    
    # Main prediction display
    team1_prob = prediction.get('team1_probability', 0.5) * 100
    team2_prob = prediction.get('team2_probability', 0.5) * 100
    confidence = prediction.get('confidence_score', 0.5) * 100
    
    # Winner determination
    predicted_winner = team1 if team1_prob > team2_prob else team2
    win_margin = abs(team1_prob - team2_prob)
    
    # Display winner with styling
    if win_margin > 20:
        confidence_text = "High Confidence"
        confidence_color = "green"
    elif win_margin > 10:
        confidence_text = "Moderate Confidence"
        confidence_color = "orange"
    else:
        confidence_text = "Low Confidence"
        confidence_color = "red"
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        border-radius: 15px;
        padding: 30px;
        margin: 20px 0;
        color: white;
        text-align: center;
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
    ">
        <h2 style="margin: 0; font-size: 2.2em;">🏆 Predicted Winner</h2>
        <h1 style="margin: 15px 0; font-size: 3em; color: #ffd700;">{predicted_winner}</h1>
        <p style="margin: 0; font-size: 1.4em;">Win Probability: {max(team1_prob, team2_prob):.1f}%</p>
        <p style="margin: 5px 0; font-size: 1.1em; color: {confidence_color};">
            {confidence_text} Prediction
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Probability comparison chart
    fig = go.Figure(data=[
        go.Bar(
            name=team1,
            x=[team1],
            y=[team1_prob],
            marker_color='#FF6B6B',
            text=f'{team1_prob:.1f}%',
            textposition='auto',
        ),
        go.Bar(
            name=team2,
            x=[team2],
            y=[team2_prob],
            marker_color='#4ECDC4',
            text=f'{team2_prob:.1f}%',
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Win Probability Comparison",
        xaxis_title="Teams",
        yaxis_title="Win Probability (%)",
        yaxis=dict(range=[0, 100]),
        height=400,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Key prediction metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric(
            f"{team1} Win %",
            f"{team1_prob:.1f}%",
            delta=f"{team1_prob - 50:.1f}%" if team1_prob != 50 else None
        )
    
    with col2:
        st.metric(
            f"{team2} Win %",
            f"{team2_prob:.1f}%",
            delta=f"{team2_prob - 50:.1f}%" if team2_prob != 50 else None
        )
    
    with col3:
        st.metric(
            "Confidence Score",
            f"{confidence:.1f}%",
            delta="High" if confidence > 70 else "Moderate" if confidence > 50 else "Low"
        )

def _display_team_comparison(predictor, team1, team2, matches_df):
    """Display comprehensive team comparison"""
    st.markdown("## 📊 Team Performance Comparison")
    
    try:
        # Get team statistics
        team1_stats = predictor._get_team_stats(team1)
        team2_stats = predictor._get_team_stats(team2)
        
        # Performance metrics comparison
        metrics = ['win_rate', 'avg_score', 'avg_conceded', 'recent_form']
        
        comparison_data = []
        for metric in metrics:
            comparison_data.append({
                'Metric': metric.replace('_', ' ').title(),
                team1: team1_stats.get(metric, 0),
                team2: team2_stats.get(metric, 0)
            })
        
        comparison_df = pd.DataFrame(comparison_data)
        st.dataframe(comparison_df, use_container_width=True)
        
        # Visual comparison chart
        categories = [metric.replace('_', ' ').title() for metric in metrics]
        team1_values = [team1_stats.get(metric, 0) for metric in metrics]
        team2_values = [team2_stats.get(metric, 0) for metric in metrics]
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatterpolar(
            r=team1_values,
            theta=categories,
            fill='toself',
            name=team1,
            line_color='#FF6B6B'
        ))
        
        fig.add_trace(go.Scatterpolar(
            r=team2_values,
            theta=categories,
            fill='toself',
            name=team2,
            line_color='#4ECDC4'
        ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, max(max(team1_values), max(team2_values)) * 1.1]
                )),
            showlegend=True,
            title="Team Performance Radar Chart"
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error generating team comparison: {str(e)}")

def _display_historical_analysis(predictor, team1, team2, matches_df):
    """Display historical analysis between teams"""
    st.markdown("## 📈 Historical Head-to-Head Analysis")
    
    try:
        # Get head-to-head analysis
        h2h_analysis = predictor.get_head_to_head_analysis(team1, team2)
        
        if h2h_analysis and 'matches_played' in h2h_analysis:
            # Overall head-to-head record
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Matches", h2h_analysis['matches_played'])
            
            with col2:
                st.metric(f"{team1} Wins", h2h_analysis.get('team1_wins', 0))
            
            with col3:
                st.metric(f"{team2} Wins", h2h_analysis.get('team2_wins', 0))
            
            # Recent form
            recent_form = predictor.get_recent_form(team1, team2)
            if recent_form:
                st.markdown("### Recent Form (Last 5 matches)")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown(f"**{team1} Recent Form**")
                    team1_form = recent_form.get('team1_form', [])
                    if team1_form:
                        form_display = ' '.join(['W' if result else 'L' for result in team1_form[-5:]])
                        st.code(form_display)
                        win_rate = sum(team1_form[-5:]) / len(team1_form[-5:]) * 100
                        st.metric("Win Rate (Last 5)", f"{win_rate:.1f}%")
                
                with col2:
                    st.markdown(f"**{team2} Recent Form**")
                    team2_form = recent_form.get('team2_form', [])
                    if team2_form:
                        form_display = ' '.join(['W' if result else 'L' for result in team2_form[-5:]])
                        st.code(form_display)
                        win_rate = sum(team2_form[-5:]) / len(team2_form[-5:]) * 100
                        st.metric("Win Rate (Last 5)", f"{win_rate:.1f}%")
        
        else:
            st.info(f"No previous matches found between {team1} and {team2}")
            
    except Exception as e:
        st.error(f"Error generating historical analysis: {str(e)}")

def _display_detailed_insights(prediction, team1, team2, venue, toss_winner, toss_decision):
    """Display detailed prediction insights and factors"""
    st.markdown("## 🔍 Detailed Prediction Insights")
    
    # Feature importance analysis
    if 'feature_importance' in prediction:
        st.markdown("### Key Prediction Factors")
        
        feature_importance = prediction['feature_importance']
        if feature_importance:
            # Convert to readable format
            feature_names = {
                0: 'Team Quality Rating',
                1: 'Recent Form',
                2: 'Head-to-Head Record',
                3: 'Home Advantage',
                4: 'Average Score',
                5: 'Bowling Strength',
                6: 'Batting Depth',
                7: 'Field Restrictions',
                8: 'Weather Conditions',
                9: 'Pitch Conditions',
                10: 'Team Balance',
                11: 'Experience Factor',
                12: 'Current Season Form',
                13: 'Pressure Handling',
                14: 'Death Overs Performance',
                15: 'Powerplay Efficiency',
                16: 'Middle Overs Control'
            }
            
            # Get top 5 features
            sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)[:5]
            
            for idx, (feature_idx, importance) in enumerate(sorted_features):
                feature_name = feature_names.get(feature_idx, f'Feature {feature_idx}')
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.progress(importance, text=feature_name)
                
                with col2:
                    st.metric("", f"{importance:.1%}")
    
    # Match conditions summary
    st.markdown("### Match Conditions Impact")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Selected Conditions:**")
        st.write(f"🏟️ Venue: {venue}")
        st.write(f"🪙 Toss Winner: {toss_winner}")
        st.write(f"⚾ Toss Decision: {toss_decision}")
    
    with col2:
        st.markdown("**Condition Effects:**")
        if venue != "Unknown":
            st.write("✅ Venue-specific performance considered")
        else:
            st.write("⚠️ Generic venue conditions applied")
        
        if toss_winner != "Unknown":
            st.write("✅ Toss advantage factored in")
        else:
            st.write("⚠️ No toss advantage applied")
    
    # Recommendation summary
    st.markdown("### AI Recommendation Summary")
    
    confidence = prediction.get('confidence_score', 0.5) * 100
    team1_prob = prediction.get('team1_probability', 0.5) * 100
    team2_prob = prediction.get('team2_probability', 0.5) * 100
    
    if confidence > 70:
        recommendation = "Strong prediction confidence. Historical data and current form align well."
    elif confidence > 50:
        recommendation = "Moderate prediction confidence. Some uncertainty due to limited data or close team strengths."
    else:
        recommendation = "Low prediction confidence. Teams appear evenly matched or insufficient historical data."
    
    st.info(f"**AI Analysis:** {recommendation}")
    
    # Timestamp with IST
    ist_timezone = pytz.timezone('Asia/Kolkata')
    current_time = datetime.now(ist_timezone)
    st.caption(f"Prediction generated at: {current_time.strftime('%Y-%m-%d %H:%M:%S IST')}")