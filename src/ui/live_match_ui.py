"""
Live Match UI Components for T20 Cricket Predictor
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import logging
import pytz
from src.utils.live_match_helpers import (
    create_live_match_progress_chart,
    create_win_probability_timeline,
    create_match_summary_card,
    format_match_status,
    calculate_required_run_rate,
    get_match_momentum
)

logger = logging.getLogger(__name__)

def display_live_scoreboard(scores):
    """
    Display a visual live scoreboard for current match scores
    
    Args:
        scores: List of innings scores
    """
    if not scores:
        return
    
    st.markdown("#### 📊 Live Scoreboard")
    
    # Create scoreboard layout
    for i, innings in enumerate(scores):
        team_name = innings.get('inning', f'Team {i+1}').split()[0]
        runs = innings.get('runs', 0)
        wickets = innings.get('wickets', 0)
        overs = innings.get('overs', 0)
        
        # Color coding based on performance
        if overs > 0:
            run_rate = runs / overs
            if run_rate > 8:
                color = "🟢"  # Good performance
            elif run_rate > 6:
                color = "🟡"  # Average performance
            else:
                color = "🔴"  # Poor performance
        else:
            color = "⚪"
        
        # Display score in a card format
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, {color}20, {color}10);
            padding: 15px;
            border-radius: 10px;
            margin: 10px 0;
            border-left: 5px solid #1f77b4;
        ">
            <h4>{color} {team_name}</h4>
            <h2>{runs}/{wickets} ({overs} overs)</h2>
            <p>Run Rate: {runs/max(overs, 0.1):.2f}</p>
        </div>
        """, unsafe_allow_html=True)

def display_live_matches_dashboard(live_predictor):
    """
    Display the main live matches dashboard
    
    Args:
        live_predictor: LiveMatchPredictor instance
    """
    st.title("🔴 Live T20 Matches & Predictions")
    st.markdown("""
    ### Real-time Match Analysis & Winner Prediction
    
    Stay updated with live T20 matches happening around the world and get AI-powered predictions
    for match outcomes based on current match situations and historical data.
    """)
    
    # Add refresh controls
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        auto_refresh = st.checkbox("Auto-refresh every 30 seconds", value=False, key="match_ui_auto_refresh")
    
    with col2:
        if st.button("🔄 Refresh Now"):
            st.rerun()
    
    with col3:
        ist_timezone = pytz.timezone('Asia/Kolkata')
        ist_time = datetime.now(ist_timezone).strftime('%H:%M:%S IST')
        st.write(f"Last updated: {ist_time}")
    
    # Add auto-refresh functionality
    if auto_refresh:
        import time
        time.sleep(30)
        st.rerun()
    
    # Fetch live matches
    with st.spinner("Fetching live matches..."):
        live_matches = live_predictor.get_live_matches()
    
    if not live_matches:
        st.warning("No live T20 matches found at the moment. Please check back later.")
        st.info("The system fetches data from live cricket APIs. Make sure you have a stable internet connection.")
        return
    
    st.success(f"Found {len(live_matches)} live T20 match(es)")
    
    # Display matches in tabs if multiple matches
    if len(live_matches) == 1:
        display_single_match_analysis(live_matches[0], live_predictor)
    else:
        # Create tabs for multiple matches
        match_tabs = []
        for i, match in enumerate(live_matches):
            teams = match.get('teams', [])
            if len(teams) >= 2:
                tab_name = f"{teams[0]} vs {teams[1]}"
            else:
                tab_name = f"Match {i+1}"
            match_tabs.append(tab_name)
        
        tabs = st.tabs(match_tabs)
        
        for i, tab in enumerate(tabs):
            with tab:
                if i < len(live_matches):
                    display_single_match_analysis(live_matches[i], live_predictor)

def display_single_match_analysis(match_data, live_predictor):
    """
    Display detailed analysis for a single live match
    
    Args:
        match_data: Match data from API
        live_predictor: LiveMatchPredictor instance
    """
    try:
        # Get match summary
        match_summary = live_predictor.get_match_summary(match_data)
        
        if 'error' in match_summary:
            st.error(f"Error processing match data: {match_summary['error']}")
            return
        
        # Display match header
        teams = match_summary.get('teams', {})
        team1 = teams.get('team1', 'Team 1')
        team2 = teams.get('team2', 'Team 2')
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            st.markdown(f"### {team1}")
            
        with col2:
            st.markdown("### VS")
            
        with col3:
            st.markdown(f"### {team2}")
        
        # Display match information
        st.markdown("---")
        
        info_col1, info_col2, info_col3 = st.columns(3)
        
        with info_col1:
            st.markdown("**Venue:**")
            st.write(match_summary.get('venue', 'Unknown'))
            
        with info_col2:
            st.markdown("**Series:**")
            st.write(match_summary.get('series', 'Unknown'))
            
        with info_col3:
            st.markdown("**Status:**")
            status = match_summary.get('status', 'Unknown')
            if match_summary.get('match_started', False):
                if match_summary.get('match_ended', False):
                    st.success("Match Completed")
                else:
                    st.info("Live Match")
            else:
                st.warning("Match Not Started")
        
        # Display current scores if available
        scores = match_summary.get('scores', [])
        if scores:
            st.markdown("### Live Match Status")
            
            # Create a live scoreboard
            display_live_scoreboard(scores)
            
            # Display detailed scores in expandable sections
            for i, innings in enumerate(scores):
                inning_name = innings.get('inning', f'Innings {i+1}')
                runs = innings.get('runs', 0)
                wickets = innings.get('wickets', 0)
                overs = innings.get('overs', 0)
                
                # Create expandable section for each innings
                with st.expander(f"{inning_name}: {runs}/{wickets} ({overs} overs)", expanded=True):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Runs", runs)
                    with col2:
                        st.metric("Wickets", wickets)
                    with col3:
                        st.metric("Overs", overs)
                    with col4:
                        if overs > 0:
                            run_rate = runs / overs
                            st.metric("Run Rate", f"{run_rate:.2f}")
                        else:
                            st.metric("Run Rate", "0.00")
            
            # Add chase analysis for second innings
            if len(scores) >= 2:
                st.markdown("### Chase Analysis")
                _display_chase_analysis(scores)
        
        # Get and display prediction
        st.markdown("### AI Prediction Analysis")
        
        with st.spinner("Analyzing match and generating predictions..."):
            prediction = live_predictor.predict_live_match_winner(match_data)
        
        if 'error' in prediction:
            st.error(f"Prediction error: {prediction['error']}")
            return
        
        # Display prediction results
        display_match_prediction_results(prediction)
        
        # Display additional insights
        display_match_insights(prediction, match_summary)
        
        # Display enhanced visualizations
        display_enhanced_match_visualizations(match_data, prediction)
        
    except Exception as e:
        logger.error(f"Error in single match analysis: {str(e)}")
        st.error("Error analyzing match data. Please refresh the page.")

def display_match_prediction_results(prediction):
    """
    Display match prediction results with visualizations
    
    Args:
        prediction: Prediction results dictionary
    """
    team1 = prediction.get('team1', 'Team 1')
    team2 = prediction.get('team2', 'Team 2')
    team1_prob = prediction.get('team1_win_probability', 0.5)
    team2_prob = prediction.get('team2_win_probability', 0.5)
    predicted_winner = prediction.get('predicted_winner', 'Unknown')
    confidence = prediction.get('confidence', 0.5)
    
    # Winner prediction
    st.markdown("#### Predicted Winner")
    winner_col1, winner_col2 = st.columns([2, 1])
    
    with winner_col1:
        if team1_prob > team2_prob:
            st.success(f"🏆 **{predicted_winner}** is predicted to win")
        else:
            st.success(f"🏆 **{predicted_winner}** is predicted to win")
    
    with winner_col2:
        st.metric("Prediction Confidence", f"{confidence*100:.1f}%")
    
    # Win probabilities
    st.markdown("#### Win Probabilities")
    
    prob_col1, prob_col2 = st.columns(2)
    
    with prob_col1:
        st.metric(
            label=f"{team1} Win Probability",
            value=f"{team1_prob*100:.1f}%"
        )
    
    with prob_col2:
        st.metric(
            label=f"{team2} Win Probability", 
            value=f"{team2_prob*100:.1f}%"
        )
    
    # Create win probability visualization
    fig = create_win_probability_gauge(team1, team2, team1_prob, team2_prob)
    chart_key = f"win_prob_gauge_{team1}_{team2}_{datetime.now().strftime('%H%M%S')}"
    st.plotly_chart(fig, use_container_width=True, key=chart_key)

def create_win_probability_gauge(team1, team2, team1_prob, team2_prob):
    """
    Create a gauge chart showing win probabilities
    
    Args:
        team1: First team name
        team2: Second team name
        team1_prob: Team 1 win probability
        team2_prob: Team 2 win probability
        
    Returns:
        Plotly figure object
    """
    fig = go.Figure()
    
    # Create bar chart for probabilities
    fig.add_trace(go.Bar(
        x=[team1, team2],
        y=[team1_prob * 100, team2_prob * 100],
        marker_color=['#1f77b4', '#ff7f0e'],
        text=[f'{team1_prob*100:.1f}%', f'{team2_prob*100:.1f}%'],
        textposition='auto',
        name='Win Probability'
    ))
    
    fig.update_layout(
        title="Win Probability Comparison",
        xaxis_title="Teams",
        yaxis_title="Win Probability (%)",
        yaxis=dict(range=[0, 100]),
        showlegend=False,
        height=400
    )
    
    return fig

def display_match_insights(prediction, match_summary):
    """
    Display additional match insights and analysis
    
    Args:
        prediction: Prediction results
        match_summary: Match summary data
    """
    st.markdown("### Match Insights")
    
    prediction_type = prediction.get('prediction_type', 'unknown')
    
    # Display prediction type information
    if prediction_type == 'live_adjusted':
        st.info("🔄 Prediction updated based on current match situation")
        
        live_factors = prediction.get('live_factors', {})
        current_innings = live_factors.get('current_innings', 0)
        
        if current_innings > 0:
            st.markdown("#### Live Match Analysis")
            
            latest_score = live_factors.get('latest_score', {})
            if latest_score:
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Current Runs", latest_score.get('r', 0))
                
                with col2:
                    st.metric("Wickets Lost", latest_score.get('w', 0))
                
                with col3:
                    st.metric("Overs Completed", latest_score.get('o', 0))
    
    elif prediction_type == 'pre_match':
        st.info("📊 Pre-match prediction based on historical performance")
    
    # Display key factors if available
    key_factors = prediction.get('key_factors', [])
    if key_factors:
        st.markdown("#### Key Factors Influencing Prediction")
        for i, factor in enumerate(key_factors[:3], 1):
            st.write(f"{i}. {factor}")
    
    # Match status insights
    if match_summary.get('match_started', False) and not match_summary.get('match_ended', False):
        st.markdown("#### Live Match Status")
        st.success("✅ This is a live match - predictions are updated based on current performance")
    elif match_summary.get('match_ended', False):
        st.markdown("#### Match Completed")
        st.info("ℹ️ This match has been completed")
    else:
        st.markdown("#### Upcoming Match")
        st.warning("⏳ This match hasn't started yet - showing pre-match prediction")

def display_live_matches_summary(live_predictor):
    """
    Display a summary view of all live matches
    
    Args:
        live_predictor: LiveMatchPredictor instance
    """
    st.markdown("### Live Matches Summary")
    
    with st.spinner("Loading live matches summary..."):
        live_matches = live_predictor.get_live_matches()
    
    if not live_matches:
        st.info("No live matches available at the moment.")
        return
    
    # Create summary table
    summary_data = []
    
    for match in live_matches:
        teams = match.get('teams', [])
        if len(teams) >= 2:
            prediction = live_predictor.predict_live_match_winner(match)
            
            if 'error' not in prediction:
                summary_data.append({
                    'Match': f"{teams[0]} vs {teams[1]}",
                    'Venue': match.get('venue', 'Unknown'),
                    'Status': match.get('status', 'Unknown'),
                    'Predicted Winner': prediction.get('predicted_winner', 'Unknown'),
                    'Confidence': f"{prediction.get('confidence', 0)*100:.1f}%"
                })
    
    if summary_data:
        df = pd.DataFrame(summary_data)
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("Could not generate predictions for current matches.")

def display_enhanced_match_visualizations(match_data, prediction_data):
    """
    Display enhanced visualizations for live match analysis
    
    Args:
        match_data: Live match data from API
        prediction_data: Prediction results
    """
    st.markdown("### Enhanced Match Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Match momentum indicator
        momentum = get_match_momentum(match_data, prediction_data)
        st.markdown("#### Match Momentum")
        st.markdown(f"{momentum['indicator']} **{momentum.get('description', 'Analysis in progress')}**")
        
        # Required run rate calculation for second innings
        if len(match_data.get('score', [])) >= 2:
            run_rate_info = calculate_required_run_rate(match_data)
            if run_rate_info:
                st.markdown("#### Required Run Rate")
                st.metric("Target", run_rate_info['target'])
                st.metric("Required Rate", f"{run_rate_info['required_rate']:.2f}")
                st.metric("Remaining Runs", run_rate_info['remaining_runs'])
    
    with col2:
        # Win probability visualization
        prob_fig = create_win_probability_timeline(match_data, prediction_data)
        if prob_fig:
            timeline_key = f"prob_timeline_{datetime.now().strftime('%H%M%S%f')}"
            st.plotly_chart(prob_fig, use_container_width=True, key=timeline_key)
        
        # Match progress gauge
        progress_fig = create_live_match_progress_chart(match_data, prediction_data)
        if progress_fig:
            progress_key = f"progress_chart_{datetime.now().strftime('%H%M%S%f')}"
            st.plotly_chart(progress_fig, use_container_width=True, key=progress_key)


def _display_chase_analysis(scores):
    """
    Display comprehensive chase analysis including target, required run rate, etc.
    
    Args:
        scores: List of innings scores from match data
    """
    if len(scores) < 2:
        return
    
    first_innings = scores[0]
    second_innings = scores[1]
    
    # Extract data
    first_innings_runs = first_innings.get('runs', 0)
    first_innings_wickets = first_innings.get('wickets', 0)
    first_innings_overs = first_innings.get('overs', 0)
    
    current_runs = second_innings.get('runs', 0)
    current_wickets = second_innings.get('wickets', 0)
    current_overs = second_innings.get('overs', 0)
    
    # Calculate chase metrics
    target = first_innings_runs + 1
    runs_needed = target - current_runs
    overs_remaining = 20 - current_overs
    balls_remaining = int(overs_remaining * 6)
    wickets_remaining = 10 - current_wickets
    
    # Required run rate calculation
    if overs_remaining > 0:
        required_run_rate = runs_needed / overs_remaining
    else:
        required_run_rate = 0
    
    # Current run rate
    if current_overs > 0:
        current_run_rate = current_runs / current_overs
    else:
        current_run_rate = 0
    
    # Display chase dashboard
    st.markdown("#### 🎯 Chase Dashboard")
    
    # Key metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Target Score",
            value=target,
            help="Total runs needed to win"
        )
    
    with col2:
        st.metric(
            label="Runs Needed",
            value=runs_needed,
            delta=f"{runs_needed} to win" if runs_needed > 0 else "TARGET ACHIEVED!",
            delta_color="normal" if runs_needed > 0 else "inverse"
        )
    
    with col3:
        st.metric(
            label="Required Run Rate",
            value=f"{required_run_rate:.2f}",
            delta=f"vs current {current_run_rate:.2f}",
            delta_color="normal" if required_run_rate <= current_run_rate else "inverse"
        )
    
    with col4:
        st.metric(
            label="Balls Remaining",
            value=balls_remaining,
            delta=f"{wickets_remaining} wickets in hand"
        )
    
    # Additional chase analysis
    st.markdown("#### 📊 Chase Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Run rate comparison
        st.markdown("**Run Rate Analysis:**")
        run_rate_diff = required_run_rate - current_run_rate
        
        if run_rate_diff <= 0:
            st.success("✅ Ahead of required run rate")
        elif run_rate_diff <= 2:
            st.info("⚖️ Close to required run rate")
        elif run_rate_diff <= 4:
            st.warning("⚠️ Behind required run rate")
        else:
            st.error("🚨 Well behind required run rate")
        
        st.write(f"Difference: {abs(run_rate_diff):.2f} runs per over")
    
    with col2:
        # Chase difficulty assessment
        st.markdown("**Chase Difficulty:**")
        
        if required_run_rate <= 6:
            difficulty = "🟢 Easy Chase"
            difficulty_desc = "Very achievable target"
        elif required_run_rate <= 8:
            difficulty = "🟡 Moderate Chase"
            difficulty_desc = "Balanced contest"
        elif required_run_rate <= 10:
            difficulty = "🟠 Challenging Chase"
            difficulty_desc = "Requires good batting"
        elif required_run_rate <= 12:
            difficulty = "🔴 Difficult Chase"
            difficulty_desc = "Very challenging target"
        else:
            difficulty = "⚫ Almost Impossible"
            difficulty_desc = "Extremely difficult target"
        
        st.markdown(f"**{difficulty}**")
        st.write(difficulty_desc)
    
    # Projection analysis
    if overs_remaining > 0 and wickets_remaining > 0:
        st.markdown("#### 🔮 Match Projections")
        
        # Calculate various scenarios
        if current_run_rate > 0:
            projected_score = current_runs + (current_run_rate * overs_remaining)
        else:
            projected_score = current_runs
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                label="If Current Rate Continues",
                value=f"{projected_score:.0f}",
                delta=f"{'Win' if projected_score >= target else 'Lose'} by {abs(projected_score - target + 1):.0f} runs"
            )
        
        with col2:
            # Conservative projection (90% of current rate)
            conservative_score = current_runs + (current_run_rate * 0.9 * overs_remaining)
            st.metric(
                label="Conservative Projection",
                value=f"{conservative_score:.0f}",
                delta=f"{'Win' if conservative_score >= target else 'Lose'} by {abs(conservative_score - target + 1):.0f} runs"
            )
        
        with col3:
            # Aggressive projection (110% of current rate)
            aggressive_score = current_runs + (current_run_rate * 1.1 * overs_remaining)
            st.metric(
                label="Aggressive Projection",
                value=f"{aggressive_score:.0f}",
                delta=f"{'Win' if aggressive_score >= target else 'Lose'} by {abs(aggressive_score - target + 1):.0f} runs"
            )
        
        # Key milestones
        st.markdown("#### 🎯 Key Milestones")
        
        milestone_overs = [5, 10, 15]
        milestone_data = []
        
        for over in milestone_overs:
            if over <= overs_remaining:
                runs_at_milestone = current_runs + (required_run_rate * over)
                milestone_data.append({
                    "Milestone": f"After {over} overs",
                    "Required Score": f"{runs_at_milestone:.0f}",
                    "Run Rate Needed": f"{required_run_rate:.2f}"
                })
        
        if milestone_data:
            milestone_df = pd.DataFrame(milestone_data)
            st.dataframe(milestone_df, use_container_width=True, hide_index=True)
    
    # Wicket pressure analysis
    if wickets_remaining <= 5:
        st.markdown("#### ⚠️ Wicket Pressure")
        
        if wickets_remaining <= 2:
            st.error(f"Critical situation: Only {wickets_remaining} wickets remaining!")
        elif wickets_remaining <= 4:
            st.warning(f"Pressure building: {wickets_remaining} wickets remaining")
        else:
            st.info(f"Middle order pressure: {wickets_remaining} wickets remaining")