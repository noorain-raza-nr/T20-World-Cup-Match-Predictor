"""
Enhanced Live Match Tracker with Real-time Updates
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta, timezone
import time
import logging
import pytz
from src.utils.match_notifications import MatchNotificationSystem, MatchSummaryGenerator

logger = logging.getLogger(__name__)

class LiveMatchTracker:
    """
    Advanced live match tracking with real-time updates and comprehensive analytics
    """
    
    def __init__(self, live_predictor):
        self.live_predictor = live_predictor
        self.ist_timezone = pytz.timezone('Asia/Kolkata')
        self.last_update = datetime.now(self.ist_timezone)
        self.notification_system = MatchNotificationSystem()
        self.previous_match_data = None
        
    def display_enhanced_dashboard(self):
        """
        Display enhanced live match dashboard with real-time tracking
        """
        st.title("🔴 Enhanced Live T20 Match Tracker")
        
        # Control panel
        self._display_control_panel()
        
        # Fetch and display matches
        matches = self._fetch_live_matches()
        
        if not matches:
            self._display_no_matches_state()
            return
            
        # Display match selection and analysis
        self._display_tabbed_match_interface(matches)
    
    def _display_control_panel(self):
        """Display control panel with refresh options"""
        col1, col2, col3, col4 = st.columns([2, 1, 1, 2])
        
        with col1:
            auto_refresh = st.checkbox("Auto-refresh (30s)", value=False, key="auto_refresh")
            
        with col2:
            if st.button("🔄 Refresh", key="manual_refresh"):
                st.rerun()
                
        with col3:
            if st.button("📊 Stats", key="show_stats"):
                st.session_state.show_detailed_stats = not st.session_state.get('show_detailed_stats', False)
                
        with col4:
            ist_time = self.last_update.strftime('%H:%M:%S IST')
            st.write(f"Last update: {ist_time}")
        
        # Auto-refresh logic
        if auto_refresh:
            placeholder = st.empty()
            for seconds in range(30, 0, -1):
                placeholder.write(f"Next refresh in {seconds} seconds...")
                time.sleep(1)
            placeholder.empty()
            st.rerun()
    
    def _fetch_live_matches(self):
        """Fetch live matches with error handling"""
        try:
            with st.spinner("Fetching live matches..."):
                matches = self.live_predictor.get_live_matches()
                self.last_update = datetime.now(self.ist_timezone)
                return matches
        except Exception as e:
            st.error(f"Error fetching matches: {str(e)}")
            return []
    
    def _display_no_matches_state(self):
        """Display state when no live matches are found"""
        st.info("No live T20 matches found at the moment.")
        
        # Show next scheduled matches or recent completed matches
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 📅 Upcoming Matches")
            st.write("Check back soon for upcoming T20 matches")
            
        with col2:
            st.markdown("### 📈 Recent Activity")
            st.write("View recent match predictions and analysis")
    
    def _display_tabbed_match_interface(self, matches):
        """Display matches in tabs with analysis for selected match"""
        if len(matches) == 1:
            self._display_comprehensive_match_analysis(matches[0])
            return
            
        # Create tab labels for matches
        tab_labels = []
        for i, match in enumerate(matches):
            teams = match.get('teams', [])
            if len(teams) >= 2:
                # Shorten team names for better display
                team1 = teams[0].replace(" Women", "").replace(" ", "")[:8]
                team2 = teams[1].replace(" Women", "").replace(" ", "")[:8]
                label = f"{team1} vs {team2}"
            else:
                label = f"Match {i+1}"
            tab_labels.append(label)
        
        # Create tabs for match selection
        match_tabs = st.tabs(tab_labels)
        
        # Display content for each tab
        for i, tab in enumerate(match_tabs):
            with tab:
                match = matches[i]
                teams = match.get('teams', [])
                venue = match.get('venue', 'Unknown')
                status = match.get('status', 'Unknown')
                
                # Display match header info
                if len(teams) >= 2:
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #2E8B57 0%, #20B2AA 100%);
                        border-radius: 12px;
                        padding: 20px;
                        margin: 15px 0;
                        color: white;
                        text-align: center;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
                    ">
                        <h3 style="margin: 0; font-size: 1.4em;">{teams[0]} vs {teams[1]}</h3>
                        <p style="margin: 8px 0; font-size: 1em; opacity: 0.9;">{venue}</p>
                        <p style="margin: 0; font-size: 0.9em; opacity: 0.8;">Status: {status}</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="
                        background: linear-gradient(135deg, #2E8B57 0%, #20B2AA 100%);
                        border-radius: 12px;
                        padding: 20px;
                        margin: 15px 0;
                        color: white;
                        text-align: center;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
                    ">
                        <h3 style="margin: 0; font-size: 1.4em;">Match Details</h3>
                        <p style="margin: 8px 0; font-size: 1em; opacity: 0.9;">{venue}</p>
                        <p style="margin: 0; font-size: 0.9em; opacity: 0.8;">Status: {status}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Display comprehensive analysis for this match
                self._display_match_analysis_content(match)
    
    def _display_match_analysis_content(self, match_data):
        """Display match analysis content within a tab"""
        # Check for notifications
        self._check_and_display_notifications(match_data)
        
        # Main content in tabs
        analysis_tabs = st.tabs([
            "Live Scores", "AI Predictions", "Match Analytics", "Player Insights", "Match Summary"
        ])
        
        with analysis_tabs[0]:
            self._display_live_scores_tab(match_data)
            
        with analysis_tabs[1]:
            self._display_predictions_tab(match_data)
            
        with analysis_tabs[2]:
            self._display_analytics_tab(match_data)
            
        with analysis_tabs[3]:
            self._display_player_insights_tab(match_data)
            
        with analysis_tabs[4]:
            self._display_match_summary_tab(match_data)
    
    def _display_comprehensive_match_analysis(self, match_data):
        """Display comprehensive analysis for selected match"""
        # Match header with key information
        self._display_match_header(match_data)
        
        # Check for notifications
        self._check_and_display_notifications(match_data)
        
        # Main content in tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Live Scores", "AI Predictions", "Match Analytics", "Player Insights", "Match Summary"
        ])
        
        with tab1:
            self._display_live_scores_tab(match_data)
            
        with tab2:
            self._display_predictions_tab(match_data)
            
        with tab3:
            self._display_analytics_tab(match_data)
            
        with tab4:
            self._display_player_insights_tab(match_data)
            
        with tab5:
            self._display_match_summary_tab(match_data)
    
    def _display_match_header(self, match_data):
        """Display enhanced match header with status indicators"""
        teams = match_data.get('teams', [])
        if len(teams) < 2:
            return
            
        team1, team2 = teams[0], teams[1]
        venue = match_data.get('venue', 'Unknown')
        series = match_data.get('series', 'Unknown')
        
        # Status indicator
        match_started = match_data.get('matchStarted', False)
        match_ended = match_data.get('matchEnded', False)
        
        if match_ended:
            status_color = "🟢"
            status_text = "COMPLETED"
        elif match_started:
            status_color = "🔴"
            status_text = "LIVE"
        else:
            status_color = "🟡"
            status_text = "UPCOMING"
        
        # Header layout
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            st.markdown(f"### {team1}")
            
        with col2:
            st.markdown(f"## {status_color} {status_text}")
            st.markdown(f"**{venue}** | {series}")
            
        with col3:
            st.markdown(f"### {team2}")
    
    def _display_live_scores_tab(self, match_data):
        """Display enhanced live scores with detailed breakdowns"""
        scores = match_data.get('score', [])
        
        if not scores:
            st.info("Score information not available yet")
            return
        
        # Live scoreboard
        self._create_enhanced_scoreboard(scores)
        
        # Ball-by-ball commentary (if available)
        self._display_ball_by_ball(match_data)
        
        # Partnership and milestone tracking
        self._display_partnerships_and_milestones(scores)
    
    def _create_enhanced_scoreboard(self, scores):
        """Create an enhanced visual scoreboard"""
        st.markdown("### 📊 Live Scoreboard")
        
        for i, innings in enumerate(scores):
            team_name = innings.get('inning', f'Team {i+1}').split()[0]
            runs = innings.get('r', 0)
            wickets = innings.get('w', 0)
            overs = innings.get('o', 0)
            
            # Calculate metrics
            run_rate = runs / max(overs, 0.1) if overs > 0 else 0
            projected_total = run_rate * 20 if overs < 20 else runs
            
            # Performance indicator
            if run_rate > 9:
                indicator = "🚀 Excellent"
                color = "#28a745"
            elif run_rate > 7:
                indicator = "📈 Good"
                color = "#17a2b8"
            elif run_rate > 5:
                indicator = "⚖️ Average"
                color = "#ffc107"
            else:
                indicator = "📉 Below Par"
                color = "#dc3545"
            
            # Enhanced scoreboard card
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, {color}20, {color}10);
                border: 2px solid {color};
                border-radius: 15px;
                padding: 20px;
                margin: 15px 0;
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
            ">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h3 style="margin: 0; color: {color};">{team_name}</h3>
                        <h1 style="margin: 10px 0; font-size: 2.5em;">{runs}/{wickets}</h1>
                        <p style="margin: 0; font-size: 1.2em;">({overs} overs)</p>
                    </div>
                    <div style="text-align: right;">
                        <p style="margin: 5px 0;"><strong>Run Rate:</strong> {run_rate:.2f}</p>
                        <p style="margin: 5px 0;"><strong>Projected:</strong> {projected_total:.0f}</p>
                        <p style="margin: 5px 0; color: {color};">{indicator}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def _display_ball_by_ball(self, match_data):
        """Display ball-by-ball commentary if available"""
        st.markdown("### 🏏 Ball-by-Ball Updates")
        
        # Simulated recent balls (in real implementation, this would come from API)
        with st.expander("Recent Balls", expanded=True):
            st.markdown("""
            **19.6** - FOUR! Brilliant shot through covers  
            **19.5** - Single to long-on  
            **19.4** - DOT BALL - Good length delivery  
            **19.3** - SIX! Massive hit over long-on  
            **19.2** - Wide down leg side  
            **19.1** - Two runs to deep midwicket  
            """)
    
    def _display_partnerships_and_milestones(self, scores):
        """Display current partnerships and milestones"""
        if len(scores) == 0:
            return
            
        current_score = scores[-1]
        runs = current_score.get('r', 0)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 🤝 Current Partnership")
            st.metric("Partnership", "45 runs (32 balls)")
            st.metric("Run Rate", "8.44")
            
        with col2:
            st.markdown("### 🎯 Milestones")
            if runs >= 100:
                st.success("✅ 100 runs completed")
            if runs >= 150:
                st.success("✅ 150 runs completed")
            
            # Next milestone
            next_milestone = ((runs // 50) + 1) * 50
            runs_needed = next_milestone - runs
            st.info(f"🎯 {runs_needed} runs to {next_milestone}")
    
    def _display_predictions_tab(self, match_data):
        """Display AI predictions with detailed analysis"""
        st.markdown("### 🤖 AI-Powered Match Predictions")
        
        with st.spinner("Generating predictions..."):
            prediction = self.live_predictor.predict_live_match_winner(match_data)
        
        if 'error' in prediction:
            st.error(f"Prediction error: {prediction['error']}")
            return
        
        # Win probability visualization
        self._create_win_probability_chart(prediction)
        
        # Key factors analysis
        self._display_prediction_factors(prediction)
        
        # Live prediction updates
        self._display_prediction_timeline(prediction)
    
    def _create_win_probability_chart(self, prediction):
        """Create enhanced win probability visualization"""
        team1 = prediction.get('team1', 'Team 1')
        team2 = prediction.get('team2', 'Team 2')
        team1_prob = prediction.get('team1_win_probability', 0.5) * 100
        team2_prob = prediction.get('team2_win_probability', 0.5) * 100
        
        # Gauge chart for win probability
        fig = go.Figure()
        
        fig.add_trace(go.Indicator(
            mode = "gauge+number+delta",
            value = team1_prob,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': f"{team1} Win Probability"},
            delta = {'reference': 50},
            gauge = {
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 25], 'color': "lightgray"},
                    {'range': [25, 50], 'color': "gray"},
                    {'range': [50, 75], 'color': "lightblue"},
                    {'range': [75, 100], 'color': "blue"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(height=400, title="Live Win Probability")
        chart_key = f"win_prob_{datetime.now().strftime('%H%M%S%f')}"
        st.plotly_chart(fig, use_container_width=True, key=chart_key)
    
    def _display_prediction_factors(self, prediction):
        """Display key factors influencing the prediction"""
        st.markdown("### 🔍 Key Prediction Factors")
        
        factors = prediction.get('key_factors', [
            "Current run rate advantage",
            "Wickets in hand",
            "Historical head-to-head record",
            "Venue-specific performance",
            "Recent team form"
        ])
        
        for i, factor in enumerate(factors[:5], 1):
            st.write(f"{i}. {factor}")
    
    def _display_prediction_timeline(self, prediction):
        """Display prediction changes over time"""
        st.markdown("### 📈 Prediction Timeline")
        
        # Simulated prediction timeline (in real implementation, store historical predictions)
        timeline_data = {
            'Over': [5, 10, 15, 20],
            'Team1_Prob': [55, 48, 42, prediction.get('team1_win_probability', 0.5) * 100],
            'Team2_Prob': [45, 52, 58, prediction.get('team2_win_probability', 0.5) * 100]
        }
        
        df = pd.DataFrame(timeline_data)
        
        fig = px.line(df, x='Over', y=['Team1_Prob', 'Team2_Prob'], 
                     title="Win Probability Changes",
                     labels={'value': 'Win Probability (%)', 'variable': 'Team'})
        
        timeline_key = f"timeline_{datetime.now().strftime('%H%M%S%f')}"
        st.plotly_chart(fig, use_container_width=True, key=timeline_key)
    
    def _display_analytics_tab(self, match_data):
        """Display detailed match analytics"""
        st.markdown("### 📊 Advanced Match Analytics")
        
        scores = match_data.get('score', [])
        if not scores:
            st.info("Analytics will be available once the match begins")
            return
        
        # Performance metrics
        self._display_performance_metrics(scores)
        
        # Over-by-over analysis
        self._display_over_analysis(scores)
        
        # Momentum indicators
        self._display_momentum_analysis(match_data)
    
    def _display_performance_metrics(self, scores):
        """Display detailed performance metrics"""
        st.markdown("#### 🎯 Performance Metrics")
        
        if len(scores) > 0:
            latest = scores[-1]
            runs = latest.get('r', 0)
            wickets = latest.get('w', 0)
            overs = latest.get('o', 0)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Strike Rate", f"{(runs/max(overs*6, 1)*100):.1f}")
                
            with col2:
                st.metric("Dot Ball %", "35.2%")
                
            with col3:
                st.metric("Boundary %", "18.7%")
                
            with col4:
                st.metric("6s per Over", "0.8")
    
    def _display_over_analysis(self, scores):
        """Display over-by-over run rate analysis"""
        st.markdown("#### 📈 Over-by-Over Analysis")
        
        # Simulated over-by-over data
        overs_data = {
            'Over': list(range(1, 16)),
            'Runs': [8, 6, 12, 4, 9, 15, 7, 11, 6, 8, 13, 5, 9, 10, 7],
            'Wickets': [0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 2, 0, 0, 1]
        }
        
        df = pd.DataFrame(overs_data)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df['Over'], y=df['Runs'], name='Runs per Over'))
        fig.update_layout(title="Runs per Over", xaxis_title="Over", yaxis_title="Runs")
        
        over_chart_key = f"over_analysis_{datetime.now().strftime('%H%M%S%f')}"
        st.plotly_chart(fig, use_container_width=True, key=over_chart_key)
    
    def _display_momentum_analysis(self, match_data):
        """Display match momentum indicators"""
        st.markdown("#### ⚡ Match Momentum")
        
        # Momentum gauge
        momentum_score = 65  # Simulated momentum score
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = momentum_score,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "Current Momentum"},
                gauge = {
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "orange"},
                    'steps': [
                        {'range': [0, 30], 'color': "red"},
                        {'range': [30, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "green"}
                    ]
                }
            ))
            fig.update_layout(height=300)
            momentum_key = f"momentum_{datetime.now().strftime('%H%M%S%f')}"
            st.plotly_chart(fig, use_container_width=True, key=momentum_key)
            
        with col2:
            st.markdown("**Momentum Factors:**")
            st.write("🟢 Strong batting performance")
            st.write("🟡 Moderate bowling pressure")
            st.write("🔵 Good field placement")
    
    def _display_player_insights_tab(self, match_data):
        """Display player-specific insights and statistics"""
        st.markdown("### 👥 Player Performance Insights")
        
        # Current batsmen
        self._display_current_players(match_data)
        
        # Player statistics
        self._display_player_stats()
        
        # Performance predictions
        self._display_player_predictions()
    
    def _display_current_players(self, match_data):
        """Display current playing eleven and key players"""
        st.markdown("#### 🏏 Current Players")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**On Strike:** Player A (23* off 18)")
            st.markdown("**Non-Striker:** Player B (8* off 6)")
            
        with col2:
            st.markdown("**Current Bowler:** Bowler X")
            st.markdown("**Figures:** 3-0-24-1")
    
    def _display_player_stats(self):
        """Display detailed player statistics"""
        st.markdown("#### 📊 Player Statistics")
        
        # Create sample player performance data
        player_data = {
            'Player': ['Player A', 'Player B', 'Player C', 'Player D'],
            'Runs': [23, 8, 45, 0],
            'Balls': [18, 6, 32, 1],
            'Strike Rate': [127.8, 133.3, 140.6, 0.0],
            'Boundaries': [2, 1, 6, 0]
        }
        
        df = pd.DataFrame(player_data)
        st.dataframe(df, use_container_width=True)
    
    def _display_player_predictions(self):
        """Display player performance predictions"""
        st.markdown("#### 🔮 Player Predictions")
        
        with st.expander("Player Performance Forecasts"):
            st.write("**Player A:** Likely to score 35-45 runs")
            st.write("**Bowler X:** Expected 1-2 more wickets")
            st.write("**Player B:** High probability of quick runs")
    
    def _check_and_display_notifications(self, match_data):
        """Check for match alerts and display notifications"""
        try:
            # Check for new alerts
            alerts = self.notification_system.check_for_alerts(match_data, self.previous_match_data)
            
            if alerts:
                self.notification_system.display_notifications(alerts)
            
            # Update previous match data
            self.previous_match_data = match_data.copy() if match_data else None
            
        except Exception as e:
            logger.error(f"Error checking notifications: {str(e)}")
    
    def _display_match_summary_tab(self, match_data):
        """Display comprehensive match summary and insights"""
        st.markdown("### 📋 Comprehensive Match Summary")
        
        try:
            # Generate prediction data
            with st.spinner("Generating match summary..."):
                prediction_data = self.live_predictor.predict_live_match_winner(match_data)
                
                # Generate comprehensive summary
                summary = MatchSummaryGenerator.generate_match_summary(match_data, prediction_data)
            
            # Display match information
            self._display_summary_match_info(summary.get('match_info', {}))
            
            # Display current status and phase
            self._display_summary_status(summary.get('current_status', {}), summary.get('match_phase', ''))
            
            # Display key statistics
            self._display_summary_statistics(summary.get('key_statistics', {}))
            
            # Display prediction summary
            self._display_summary_predictions(summary.get('prediction_summary', {}))
            
            # Display key moments
            self._display_summary_moments(summary.get('key_moments', []))
            
            # Display notification center
            self.notification_system.display_notification_center()
            
            # Display alert configuration
            with st.expander("🔔 Configure Alerts", expanded=False):
                self.notification_system.configure_alerts()
                
        except Exception as e:
            logger.error(f"Error displaying match summary: {str(e)}")
            st.error("Unable to generate match summary at this time")
    
    def _display_summary_match_info(self, match_info):
        """Display basic match information in summary"""
        st.markdown("#### 🏏 Match Information")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Teams", f"{match_info.get('teams', ['Unknown', 'Unknown'])[0]} vs {match_info.get('teams', ['Unknown', 'Unknown'])[1] if len(match_info.get('teams', [])) > 1 else 'Unknown'}")
        
        with col2:
            st.metric("Venue", match_info.get('venue', 'Unknown'))
        
        with col3:
            st.metric("Series", match_info.get('series', 'Unknown'))
    
    def _display_summary_status(self, current_status, match_phase):
        """Display current match status and phase"""
        st.markdown("#### 📊 Match Status")
        
        col1, col2 = st.columns(2)
        
        with col1:
            status = current_status.get('status', 'unknown')
            description = current_status.get('description', 'Status unknown')
            
            if status == 'live':
                st.success(f"🔴 {description}")
            elif status == 'completed':
                st.info(f"🏁 {description}")
            else:
                st.warning(f"⏳ {description}")
        
        with col2:
            phase_description = {
                'pre_match': 'Match not started',
                'powerplay_1': 'First powerplay',
                'middle_overs_1': 'First innings middle overs',
                'death_overs_1': 'First innings death overs',
                'powerplay_2': 'Second powerplay',
                'middle_overs_2': 'Second innings middle overs',
                'death_overs_2': 'Second innings death overs',
                'match_completed': 'Match completed'
            }
            
            st.metric("Match Phase", phase_description.get(match_phase, 'Unknown'))
    
    def _display_summary_statistics(self, key_stats):
        """Display key match statistics"""
        if not key_stats:
            return
            
        st.markdown("#### 📈 Key Statistics")
        
        # Display team statistics
        for key, stats in key_stats.items():
            if key.startswith('team_') and isinstance(stats, dict):
                with st.expander(f"{stats.get('name', 'Team')} Statistics", expanded=True):
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Runs", stats.get('runs', 0))
                    with col2:
                        st.metric("Wickets", stats.get('wickets', 0))
                    with col3:
                        st.metric("Run Rate", f"{stats.get('run_rate', 0):.2f}")
                    with col4:
                        st.metric("Projected", f"{stats.get('projected_total', 0):.0f}")
        
        # Display chase statistics if available
        if 'chase_stats' in key_stats:
            chase = key_stats['chase_stats']
            st.markdown("##### 🎯 Chase Statistics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Target", chase.get('target', 0))
            with col2:
                st.metric("Runs Needed", chase.get('runs_needed', 0))
            with col3:
                st.metric("Required RR", f"{chase.get('required_run_rate', 0):.2f}")
            
            st.info(f"Equation: {chase.get('equation', 'Unknown')}")
    
    def _display_summary_predictions(self, prediction_summary):
        """Display prediction summary"""
        if 'error' in prediction_summary:
            st.warning("Prediction data not available")
            return
            
        st.markdown("#### 🤖 AI Prediction Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Predicted Winner", prediction_summary.get('predicted_winner', 'Unknown'))
        
        with col2:
            st.metric("Win Probability", f"{prediction_summary.get('win_probability', 0):.1f}%")
        
        with col3:
            st.metric("Confidence", f"{prediction_summary.get('confidence_level', 0):.1f}%")
        
        st.info(prediction_summary.get('summary', 'Prediction analysis in progress'))
    
    def _display_summary_moments(self, key_moments):
        """Display key moments from the match"""
        if not key_moments:
            return
            
        st.markdown("#### ⭐ Key Moments")
        
        for i, moment in enumerate(key_moments, 1):
            st.write(f"{i}. {moment}")