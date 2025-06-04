"""
Match Notification System for Live Cricket Updates
Provides real-time alerts and notifications for key match events
"""

import streamlit as st
from datetime import datetime, timedelta
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class MatchNotificationSystem:
    """
    System for managing real-time match notifications and alerts
    """
    
    def __init__(self):
        self.notification_history = []
        self.alert_thresholds = {
            'wicket': True,
            'boundary': True,
            'six': True,
            'milestone': True,
            'target_achieved': True,
            'close_finish': True
        }
    
    def check_for_alerts(self, current_match_data: Dict[str, Any], previous_match_data: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Check for match events that should trigger alerts
        
        Args:
            current_match_data: Current match state
            previous_match_data: Previous match state for comparison
            
        Returns:
            List of alert notifications
        """
        alerts = []
        
        if not previous_match_data:
            return alerts
        
        current_scores = current_match_data.get('score', [])
        previous_scores = previous_match_data.get('score', [])
        
        # Check for score changes
        alerts.extend(self._check_score_alerts(current_scores, previous_scores))
        
        # Check for milestone alerts
        alerts.extend(self._check_milestone_alerts(current_scores, previous_scores))
        
        # Check for match situation alerts
        alerts.extend(self._check_situation_alerts(current_match_data, previous_match_data))
        
        return alerts
    
    def _check_score_alerts(self, current_scores: List[Dict], previous_scores: List[Dict]) -> List[Dict[str, Any]]:
        """Check for score-related alerts"""
        alerts = []
        
        if len(current_scores) != len(previous_scores):
            return alerts
        
        for i, (current, previous) in enumerate(zip(current_scores, previous_scores)):
            current_runs = current.get('r', 0)
            previous_runs = previous.get('r', 0)
            current_wickets = current.get('w', 0)
            previous_wickets = previous.get('w', 0)
            
            runs_scored = current_runs - previous_runs
            wickets_fallen = current_wickets - previous_wickets
            
            # Wicket alert
            if wickets_fallen > 0 and self.alert_thresholds['wicket']:
                alerts.append({
                    'type': 'wicket',
                    'title': 'WICKET!',
                    'message': f"Wicket falls! {current.get('inning', 'Team')} now {current_runs}/{current_wickets}",
                    'priority': 'high',
                    'timestamp': datetime.now()
                })
            
            # Boundary alerts
            if runs_scored >= 6 and self.alert_thresholds['six']:
                alerts.append({
                    'type': 'six',
                    'title': 'SIX!',
                    'message': f"Maximum! {current.get('inning', 'Team')} hits a six",
                    'priority': 'medium',
                    'timestamp': datetime.now()
                })
            elif runs_scored == 4 and self.alert_thresholds['boundary']:
                alerts.append({
                    'type': 'four',
                    'title': 'FOUR!',
                    'message': f"Boundary! {current.get('inning', 'Team')} finds the fence",
                    'priority': 'low',
                    'timestamp': datetime.now()
                })
        
        return alerts
    
    def _check_milestone_alerts(self, current_scores: List[Dict], previous_scores: List[Dict]) -> List[Dict[str, Any]]:
        """Check for milestone-related alerts"""
        alerts = []
        
        if len(current_scores) == 0:
            return alerts
        
        current = current_scores[-1]
        current_runs = current.get('r', 0)
        
        if len(previous_scores) > 0:
            previous = previous_scores[-1]
            previous_runs = previous.get('r', 0)
            
            # Check for score milestones (50, 100, 150, 200)
            milestones = [50, 100, 150, 200]
            for milestone in milestones:
                if current_runs >= milestone > previous_runs and self.alert_thresholds['milestone']:
                    alerts.append({
                        'type': 'milestone',
                        'title': f'{milestone} RUNS!',
                        'message': f"{current.get('inning', 'Team')} reaches {milestone} runs",
                        'priority': 'medium',
                        'timestamp': datetime.now()
                    })
        
        return alerts
    
    def _check_situation_alerts(self, current_match_data: Dict[str, Any], previous_match_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check for match situation alerts"""
        alerts = []
        
        current_scores = current_match_data.get('score', [])
        
        # Check for close finish in second innings
        if len(current_scores) >= 2:
            first_innings = current_scores[0]
            second_innings = current_scores[1]
            
            target = first_innings.get('r', 0) + 1
            current_score = second_innings.get('r', 0)
            current_overs = second_innings.get('o', 0)
            
            runs_needed = target - current_score
            overs_remaining = 20 - current_overs
            
            # Close finish alert (within 20 runs and 3 overs)
            if runs_needed <= 20 and overs_remaining <= 3 and runs_needed > 0:
                alerts.append({
                    'type': 'close_finish',
                    'title': 'THRILLING FINISH!',
                    'message': f"{runs_needed} runs needed in {overs_remaining:.1f} overs",
                    'priority': 'high',
                    'timestamp': datetime.now()
                })
            
            # Target achieved alert
            if current_score >= target and self.alert_thresholds['target_achieved']:
                alerts.append({
                    'type': 'target_achieved',
                    'title': 'TARGET ACHIEVED!',
                    'message': f"{second_innings.get('inning', 'Team')} wins with {20 - current_overs:.1f} overs to spare",
                    'priority': 'high',
                    'timestamp': datetime.now()
                })
        
        return alerts
    
    def display_notifications(self, alerts: List[Dict[str, Any]]):
        """Display notifications in the Streamlit interface"""
        if not alerts:
            return
        
        st.markdown("### 🚨 Live Alerts")
        
        for alert in alerts:
            priority = alert.get('priority', 'low')
            alert_type = alert.get('type', 'info')
            title = alert.get('title', 'Alert')
            message = alert.get('message', '')
            
            # Choose appropriate Streamlit alert type based on priority
            if priority == 'high':
                if alert_type in ['wicket', 'target_achieved', 'close_finish']:
                    st.error(f"🔥 **{title}** - {message}")
                else:
                    st.warning(f"⚡ **{title}** - {message}")
            elif priority == 'medium':
                if alert_type in ['six', 'milestone']:
                    st.success(f"🎉 **{title}** - {message}")
                else:
                    st.info(f"📢 **{title}** - {message}")
            else:
                st.info(f"📝 **{title}** - {message}")
        
        # Add to notification history
        self.notification_history.extend(alerts)
    
    def display_notification_center(self):
        """Display a notification center with recent alerts"""
        st.markdown("### 📱 Notification Center")
        
        if not self.notification_history:
            st.info("No recent notifications")
            return
        
        # Display recent notifications (last 10)
        recent_notifications = sorted(
            self.notification_history, 
            key=lambda x: x.get('timestamp', datetime.now()), 
            reverse=True
        )[:10]
        
        for notification in recent_notifications:
            timestamp = notification.get('timestamp', datetime.now())
            time_str = timestamp.strftime('%H:%M:%S')
            
            with st.expander(f"{notification.get('title', 'Alert')} - {time_str}", expanded=False):
                st.write(notification.get('message', ''))
                st.caption(f"Priority: {notification.get('priority', 'low').upper()}")
    
    def configure_alerts(self, match_id=None):
        """Allow users to configure alert preferences"""
        st.markdown("### ⚙️ Alert Settings")
        
        # Create unique keys based on match_id or timestamp
        key_suffix = f"_{match_id}" if match_id else f"_{int(datetime.now().timestamp())}"
        
        col1, col2 = st.columns(2)
        
        with col1:
            self.alert_thresholds['wicket'] = st.checkbox("Wicket Alerts", value=self.alert_thresholds['wicket'], key=f"alert_wicket{key_suffix}")
            self.alert_thresholds['boundary'] = st.checkbox("Boundary Alerts", value=self.alert_thresholds['boundary'], key=f"alert_boundary{key_suffix}")
            self.alert_thresholds['six'] = st.checkbox("Six Alerts", value=self.alert_thresholds['six'], key=f"alert_six{key_suffix}")
        
        with col2:
            self.alert_thresholds['milestone'] = st.checkbox("Milestone Alerts", value=self.alert_thresholds['milestone'], key=f"alert_milestone{key_suffix}")
            self.alert_thresholds['target_achieved'] = st.checkbox("Target Alerts", value=self.alert_thresholds['target_achieved'], key=f"alert_target{key_suffix}")
            self.alert_thresholds['close_finish'] = st.checkbox("Close Finish Alerts", value=self.alert_thresholds['close_finish'], key=f"alert_close{key_suffix}")

class MatchSummaryGenerator:
    """
    Generate comprehensive match summaries and highlights
    """
    
    @staticmethod
    def generate_match_summary(match_data: Dict[str, Any], prediction_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive match summary
        
        Args:
            match_data: Live match data
            prediction_data: AI prediction data
            
        Returns:
            Comprehensive match summary
        """
        teams = match_data.get('teams', [])
        scores = match_data.get('score', [])
        
        summary = {
            'match_info': {
                'teams': teams,
                'venue': match_data.get('venue', 'Unknown'),
                'series': match_data.get('series', 'Unknown'),
                'date': match_data.get('date', datetime.now().strftime('%Y-%m-%d'))
            },
            'current_status': MatchSummaryGenerator._get_current_status(match_data),
            'key_statistics': MatchSummaryGenerator._calculate_key_stats(scores),
            'prediction_summary': MatchSummaryGenerator._summarize_predictions(prediction_data),
            'match_phase': MatchSummaryGenerator._determine_match_phase(match_data),
            'key_moments': MatchSummaryGenerator._identify_key_moments(scores)
        }
        
        return summary
    
    @staticmethod
    def _get_current_status(match_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get current match status"""
        match_started = match_data.get('matchStarted', False)
        match_ended = match_data.get('matchEnded', False)
        scores = match_data.get('score', [])
        
        if match_ended:
            status = "completed"
            description = "Match has been completed"
        elif match_started:
            status = "live"
            current_innings = len(scores)
            if current_innings == 1:
                description = "First innings in progress"
            elif current_innings == 2:
                description = "Second innings in progress"
            else:
                description = "Match in progress"
        else:
            status = "upcoming"
            description = "Match not yet started"
        
        return {
            'status': status,
            'description': description,
            'innings_count': len(scores)
        }
    
    @staticmethod
    def _calculate_key_stats(scores: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate key match statistics"""
        if not scores:
            return {}
        
        stats = {}
        
        for i, innings in enumerate(scores):
            team_name = innings.get('inning', f'Team {i+1}').split()[0]
            runs = innings.get('r', 0)
            wickets = innings.get('w', 0)
            overs = innings.get('o', 0)
            
            run_rate = runs / max(overs, 0.1) if overs > 0 else 0
            
            stats[f'team_{i+1}'] = {
                'name': team_name,
                'runs': runs,
                'wickets': wickets,
                'overs': overs,
                'run_rate': run_rate,
                'projected_total': run_rate * 20 if overs < 20 else runs
            }
        
        # Calculate chase statistics if second innings
        if len(scores) >= 2:
            target = scores[0].get('r', 0) + 1
            current_score = scores[1].get('r', 0)
            current_overs = scores[1].get('o', 0)
            
            runs_needed = target - current_score
            overs_remaining = 20 - current_overs
            required_run_rate = runs_needed / max(overs_remaining, 0.1) if overs_remaining > 0 else 0
            
            stats['chase_stats'] = {
                'target': target,
                'runs_needed': runs_needed,
                'overs_remaining': overs_remaining,
                'required_run_rate': required_run_rate,
                'equation': f"{runs_needed} runs needed in {overs_remaining:.1f} overs"
            }
        
        return stats
    
    @staticmethod
    def _summarize_predictions(prediction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize AI predictions"""
        if 'error' in prediction_data:
            return {'error': 'Prediction not available'}
        
        team1 = prediction_data.get('team1', 'Team 1')
        team2 = prediction_data.get('team2', 'Team 2')
        team1_prob = prediction_data.get('team1_win_probability', 0.5)
        team2_prob = prediction_data.get('team2_win_probability', 0.5)
        predicted_winner = prediction_data.get('predicted_winner', 'Unknown')
        confidence = prediction_data.get('confidence', 0.5)
        
        return {
            'predicted_winner': predicted_winner,
            'win_probability': max(team1_prob, team2_prob) * 100,
            'confidence_level': confidence * 100,
            'prediction_type': prediction_data.get('prediction_type', 'unknown'),
            'summary': f"{predicted_winner} has {max(team1_prob, team2_prob)*100:.1f}% chance of winning"
        }
    
    @staticmethod
    def _determine_match_phase(match_data: Dict[str, Any]) -> str:
        """Determine current phase of the match"""
        scores = match_data.get('score', [])
        
        if len(scores) == 0:
            return "pre_match"
        elif len(scores) == 1:
            overs = scores[0].get('o', 0)
            if overs <= 6:
                return "powerplay_1"
            elif overs <= 15:
                return "middle_overs_1"
            else:
                return "death_overs_1"
        elif len(scores) == 2:
            overs = scores[1].get('o', 0)
            if overs <= 6:
                return "powerplay_2"
            elif overs <= 15:
                return "middle_overs_2"
            else:
                return "death_overs_2"
        else:
            return "match_completed"
    
    @staticmethod
    def _identify_key_moments(scores: List[Dict[str, Any]]) -> List[str]:
        """Identify key moments in the match"""
        key_moments = []
        
        for i, innings in enumerate(scores):
            runs = innings.get('r', 0)
            wickets = innings.get('w', 0)
            overs = innings.get('o', 0)
            team_name = innings.get('inning', f'Team {i+1}').split()[0]
            
            # Score milestones
            if runs >= 200:
                key_moments.append(f"{team_name} posted a massive 200+ total")
            elif runs >= 150:
                key_moments.append(f"{team_name} reached 150 runs")
            elif runs >= 100:
                key_moments.append(f"{team_name} crossed 100 runs")
            
            # Collapse indicators
            if wickets >= 5 and overs <= 10:
                key_moments.append(f"{team_name} lost early wickets")
            
            # High run rate
            if overs > 0:
                run_rate = runs / overs
                if run_rate >= 10:
                    key_moments.append(f"{team_name} maintained excellent run rate")
        
        return key_moments[:5]  # Return top 5 key moments