import pandas as pd
import numpy as np
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PlayerAnalytics:
    """
    Class for analyzing and predicting player performance in T20 cricket.
    This module provides detailed player statistics, form analysis, and 
    performance predictions for individual players.
    """
    
    def __init__(self, players_df):
        """
        Initialize PlayerAnalytics with player performance data
        
        Args:
            players_df: DataFrame containing player performance data
        """
        self.players_df = players_df
        
        # Ensure consistent column naming
        self._fix_column_names()
        # Rename columns to match expected names
        if 'batting_runs' in self.players_df.columns:
            self.players_df = self.players_df.rename(columns={
                'batting_runs': 'runs',
                'batting_strike_rate': 'strike_rate',
                'bowling_wickets': 'wickets',
                'bowling_economy': 'bowling_economy',
                'matches_played': 'matches'
            })
        # Add missing columns with default values to avoid errors
        required_cols = [
            'runs', 'wickets', 'strike_rate', 'bowling_economy', 
            'bowling_avg', 'batting_avg', 'matches'
        ]
        for col in required_cols:
            if col not in self.players_df.columns:
                if col == 'batting_avg':
                    self.players_df['batting_avg'] = self.players_df['batting_average'] if 'batting_average' in self.players_df.columns else 0
                elif col == 'bowling_avg':
                    self.players_df['bowling_avg'] = self.players_df['bowling_average'] if 'bowling_average' in self.players_df.columns else 0
                elif col == 'matches':
                    self.players_df['matches'] = self.players_df['matches_played'] if 'matches_played' in self.players_df.columns else 1
                else:
                    self.players_df[col] = 0
                    
        # Add required fields that are missing for predictions
        for col in ['match_id', 'date', 'venue', 'opposition', 'balls', 'fours', 'sixes', 
                    'runs_conceded', 'balls_bowled', 'dot_ball_percentage']:
            if col not in self.players_df.columns:
                self.players_df[col] = None if col in ['date', 'venue', 'opposition'] else 0
                
        logger.info(f"PlayerAnalytics initialized with {len(players_df)} player records")
    
    def _fix_column_names(self):
        """
        Ensure consistent column naming between different data formats
        """
        # Map variation of column names to our standard format
        column_mapping = {
            'batting_runs': 'runs',
            'total_runs': 'runs',
            'run_scored': 'runs',
            'runs_scored': 'runs',
            
            'batting_strike_rate': 'strike_rate',
            'strike_rt': 'strike_rate',
            
            'bowling_wickets': 'wickets',
            'total_wickets': 'wickets',
            'wickets_taken': 'wickets',
            
            'bowling_economy': 'economy',
            'economy_rt': 'economy',
            
            'batting_average': 'batting_avg',
            'batting_avg': 'batting_avg',
            'bowl_avg': 'bowling_avg',
            'bowling_average': 'bowling_avg',
            
            'matches_played': 'matches',
            'total_matches': 'matches'
        }
        
        # Rename columns if they exist in the DataFrame
        for old_col, new_col in column_mapping.items():
            if old_col in self.players_df.columns and new_col not in self.players_df.columns:
                self.players_df = self.players_df.rename(columns={old_col: new_col})
        
        # Add missing columns with default values
        required_cols = [
            'runs', 'wickets', 'strike_rate', 'economy', 
            'bowling_avg', 'batting_avg', 'matches', 'player', 'team', 'role'
        ]
        
        for col in required_cols:
            if col not in self.players_df.columns:
                if col == 'role':
                    self.players_df[col] = 'All-rounder'  # Default role
                elif col == 'player' and 'name' in self.players_df.columns:
                    self.players_df[col] = self.players_df['name']
                else:
                    self.players_df[col] = 0  # Default numeric value
        
    def get_top_players(self, team=None, role='batting', metric=None, limit=10):
        """
        Get top players based on specific metrics
        
        Args:
            team: Optional team filter
            role: 'batting' or 'bowling' to determine metrics to use
            metric: Specific metric to sort by (e.g., 'batting_strike_rate', 'bowling_economy')
            limit: Number of players to return
            
        Returns:
            DataFrame of top players sorted by the specified metric
        """
        try:
            # Filter by team if provided
            filtered_df = self.players_df if team is None else self.players_df[self.players_df['team'] == team]
            
            # Determine sorting metric based on role
            if metric is None:
                if role == 'batting':
                    metric = 'batting_runs'
                else:
                    metric = 'bowling_wickets'
            
            # Sort by specified metric and return top players
            if metric in filtered_df.columns:
                sorted_players = filtered_df.sort_values(
                    by=metric, 
                    ascending=False if role == 'batting' or metric in ['bowling_wickets'] else True
                )
                return sorted_players.head(limit)
            else:
                logger.warning(f"Metric '{metric}' not found in player data")
                return filtered_df.head(limit)
            
        except Exception as e:
            logger.error(f"Error getting top players: {str(e)}")
            return pd.DataFrame()
    
    def get_player_stats(self, player_name):
        """
        Get comprehensive statistics for a specific player
        
        Args:
            player_name: Name of the player to analyze
            
        Returns:
            Dictionary containing detailed player statistics
        """
        try:
            # Filter data for the specific player
            player_data = self.players_df[self.players_df['player'] == player_name]
            
            if player_data.empty:
                logger.warning(f"No data found for player {player_name}")
                return {}
                
            # Get the first row for the player (since our data structure is simple)
            player_row = player_data.iloc[0]
            
            # Calculate batting statistics with more realistic values
            total_runs = player_row['runs']
            matches = player_row['matches']
            avg_runs_per_match = player_row['batting_avg']
            strike_rate = player_row['strike_rate']
            
            # Estimate fours and sixes based on total runs and strike rate
            estimated_balls_faced = int(total_runs * 100 / max(1, strike_rate))
            estimated_fours = int(total_runs * 0.4 / 4)  # About 40% of runs from boundaries
            estimated_sixes = int(total_runs * 0.2 / 6)  # About 20% of runs from sixes
            
            # Calculate a realistic highest score
            highest_score = min(int(total_runs * 0.15) + 20, total_runs)  # Highest score is around 15% of total + 20
            
            batting_stats = {
                'matches_batted': matches,
                'total_runs': total_runs,
                'avg_runs_per_match': avg_runs_per_match,
                'highest_score': highest_score,
                'strike_rate': strike_rate,
                'fours': estimated_fours,
                'sixes': estimated_sixes
            }
            
            # Calculate bowling statistics with more realistic values
            total_wickets = player_row['wickets']
            economy_rate = player_row['economy'] if 'economy' in player_row else 0
            bowling_avg = player_row['bowling_avg']
            
            # Estimate balls bowled and runs conceded
            estimated_overs_bowled = int(total_wickets * 3.5)  # Average of 3.5 overs per wicket
            estimated_balls_bowled = estimated_overs_bowled * 6
            estimated_runs_conceded = int(estimated_balls_bowled * economy_rate / 6)
            
            # Estimate a realistic "best figures" based on total wickets
            best_wickets = min(int(total_wickets * 0.3) + 1, total_wickets)
            best_runs = int(best_wickets * 5.5)  # Average 5.5 runs per wicket for best spell
            
            bowling_stats = {
                'matches_bowled': matches,
                'total_wickets': total_wickets,
                'economy_rate': economy_rate,
                'best_figures': f"{best_wickets}/{best_runs}",
                'avg_wickets_per_match': total_wickets / max(1, matches),
                'bowling_avg': bowling_avg,
                'total_balls_bowled': estimated_balls_bowled,
                'total_runs_conceded': estimated_runs_conceded
            }
            
            # Get team information
            teams = [player_row['team']]
            
            # Create performance trend (simplified since we don't have per-match data)
            performance_trend = {
                'dates': [datetime.now().strftime("%Y-%m-%d")],  # Placeholder date
                'runs': [player_row['runs'] / max(1, player_row['matches'])],
                'wickets': [player_row['wickets'] / max(1, player_row['matches'])]
            }
            
            # Calculate overall player rating (0-10 scale)
            batting_rating = min(10, (batting_stats['total_runs'] / 500) + 
                              (batting_stats['strike_rate'] / 50) +
                              (batting_stats['avg_runs_per_match'] / 20))
            
            bowling_rating = min(10, (bowling_stats['total_wickets'] * 0.5) + 
                               (10 - bowling_stats['economy_rate'] if bowling_stats['economy_rate'] > 0 else 0) +
                               (bowling_stats['avg_wickets_per_match'] * 2))
            
            # Define player role based on stats and existing role field
            role = player_row['role']
            if role.lower() != 'batsman' and role.lower() != 'bowler':
                if batting_rating > 7 and bowling_rating < 5:
                    role = 'Batsman'
                elif bowling_rating > 7 and batting_rating < 5:
                    role = 'Bowler'
                else:
                    role = 'All-rounder'
                    
            # Form rating is simplified
            form_rating = min(10, 5 + batting_rating / 2)
            
            # Create comprehensive player profile
            player_profile = {
                'player_name': player_name,
                'teams': teams,
                'role': role,
                'batting': batting_stats,
                'bowling': bowling_stats,
                'performance_trend': performance_trend,
                'overall_rating': (batting_rating + bowling_rating) / 2,
                'batting_rating': batting_rating,
                'bowling_rating': bowling_rating,
                'form_rating': form_rating,
                'matches_played': player_row['matches']
            }
            
            return player_profile
            
        except Exception as e:
            logger.error(f"Error getting player stats for {player_name}: {str(e)}")
            return {}
    
    def predict_player_performance(self, player_name, opposition=None, venue=None):
        """
        Predict player performance for upcoming matches
        
        Args:
            player_name: Name of the player
            opposition: Optional opposition team
            venue: Optional venue name
            
        Returns:
            Dictionary with predicted performance metrics
        """
        try:
            # Get player base statistics
            player_profile = self.get_player_stats(player_name)
            
            if not player_profile:
                return {'error': f"No data found for player {player_name}"}
                
            # Base predictions on overall stats
            predicted_runs = player_profile['batting']['avg_runs_per_match']
            predicted_strike_rate = player_profile['batting']['strike_rate']
            predicted_wickets = player_profile['bowling']['avg_wickets_per_match']
            predicted_economy = player_profile['bowling']['economy_rate']
            
            # Apply simple adjustments based on opposition and venue
            # These are simplified since we don't have match-level data
            
            if opposition:
                # Simple adjustment (±10%) for opposition
                opposition_factor = 1.0
                if opposition in ["Australia", "India", "England"]:
                    # Stronger teams, might be harder to score against
                    opposition_factor = 0.9
                elif opposition in ["Zimbabwe", "Ireland", "Netherlands"]:
                    # Weaker teams, might be easier to score against
                    opposition_factor = 1.1
                
                predicted_runs *= opposition_factor
            
            if venue:
                # Simple venue adjustment (±5%)
                venue_factor = 1.0
                if venue in ["Eden Gardens", "Wankhede Stadium", "MCG"]:
                    # Batting-friendly venues
                    predicted_runs *= 1.05
                    predicted_wickets *= 0.95
                elif venue in ["WACA", "Gabba", "Headingley"]:
                    # Bowling-friendly venues
                    predicted_runs *= 0.95
                    predicted_wickets *= 1.05
            
            # Create prediction object
            prediction = {
                'player_name': player_name,
                'predicted_runs': round(predicted_runs, 1),
                'predicted_strike_rate': round(predicted_strike_rate, 1),
                'predicted_wickets': round(predicted_wickets, 1),
                'predicted_economy': round(predicted_economy, 1),
                'confidence_score': min(1.0, player_profile['matches_played'] / 30),  # More matches means higher confidence
                'key_factors': []
            }
            
            # Add role-specific factors
            if player_profile['role'].lower() == 'batsman':
                prediction['key_factors'].append("Pure batting specialist")
            elif player_profile['role'].lower() == 'bowler':
                prediction['key_factors'].append("Bowling specialist with limited batting ability")
            else:
                prediction['key_factors'].append("Can contribute with both bat and ball")
            
            # Add general factors based on ratings
            if player_profile['batting_rating'] > 7:
                prediction['key_factors'].append("Strong batting record in T20 cricket")
            if player_profile['bowling_rating'] > 7:
                prediction['key_factors'].append("Consistent wicket-taker in T20 format")
            if player_profile['form_rating'] > 7:
                prediction['key_factors'].append("Currently in good form")
            
            # Add opposition and venue factors if provided
            if opposition:
                prediction['key_factors'].append(f"Adjusted for match against {opposition}")
            if venue:
                prediction['key_factors'].append(f"Adjusted for conditions at {venue}")
                
            return prediction
            
        except Exception as e:
            logger.error(f"Error predicting performance for {player_name}: {str(e)}")
            return {'error': str(e)}
    
    def get_player_impact_score(self, player_name, match_type='all'):
        """
        Calculate a player's impact score based on their performance
        
        Args:
            player_name: Name of the player
            match_type: 'all', 'batting_first', 'chasing', 'winning', 'losing'
            
        Returns:
            Impact score between 0-10
        """
        try:
            # Get player profile
            player_profile = self.get_player_stats(player_name)
            
            if not player_profile:
                return 0.0
                
            # Calculate impact score based on profile ratings
            batting_impact = player_profile['batting_rating'] * 0.6
            bowling_impact = player_profile['bowling_rating'] * 0.4
            
            # Combine impacts and normalize to 0-10 scale
            total_impact = min(10, max(0, batting_impact + bowling_impact))
            
            return round(total_impact, 1)
            
        except Exception as e:
            logger.error(f"Error calculating impact score for {player_name}: {str(e)}")
            return 0.0
            
    def get_player_contribution_analysis(self, team_name):
        """
        Analyze player contributions to team success
        
        Args:
            team_name: Name of the team to analyze
            
        Returns:
            Dictionary with player contribution metrics
        """
        try:
            # Filter team data
            team_data = self.players_df[self.players_df['team'] == team_name]
            
            if team_data.empty:
                return {'error': f"No data found for team {team_name}"}
                
            # Calculate total team runs and wickets
            total_team_runs = team_data['runs'].sum() 
            total_team_wickets = team_data['wickets'].sum()
            
            # Create contribution metrics for each player
            top_contributors = []
            player_consistency = {}
            
            for _, player_row in team_data.iterrows():
                player_name = player_row['player']
                
                # Calculate contribution percentages
                runs_contribution = (player_row['runs'] / total_team_runs * 100) if total_team_runs > 0 else 0
                wickets_contribution = (player_row['wickets'] / total_team_wickets * 100) if total_team_wickets > 0 else 0
                
                # Overall contribution (weighted average)
                overall_contribution = (runs_contribution * 0.6) + (wickets_contribution * 0.4)
                
                # Consistency score (placeholder since we don't have per-match data)
                consistency_score = 5.0
                player_consistency[player_name] = consistency_score
                
                top_contributors.append({
                    'player': player_name,
                    'avg_runs_contribution': runs_contribution,
                    'avg_wickets_contribution': wickets_contribution,
                    'overall_contribution': overall_contribution,
                    'matches': player_row['matches']
                })
                
            # Sort by overall contribution
            top_contributors.sort(key=lambda x: x['overall_contribution'], reverse=True)
            
            return {
                'top_contributors': top_contributors[:10],
                'player_consistency': player_consistency,
                'team': team_name,
                'total_matches': team_data['matches'].max()
            }
            
        except Exception as e:
            logger.error(f"Error analyzing player contributions for {team_name}: {str(e)}")
            return {'error': str(e)}
            
    def get_key_player_matchups(self, team1, team2):
        """
        Identify key player matchups between two teams
        
        Args:
            team1: First team name
            team2: Second team name
            
        Returns:
            Dictionary with key player matchups and analysis
        """
        try:
            # Get players from both teams
            team1_players = self.players_df[self.players_df['team'] == team1]['player'].unique()
            team2_players = self.players_df[self.players_df['team'] == team2]['player'].unique()
            
            if len(team1_players) == 0 or len(team2_players) == 0:
                return {'error': f"Insufficient player data for {team1} vs {team2} matchup analysis"}
            
            # Create simplified matchups based on player ratings
            matchups = []
            
            for t1_player in team1_players:
                t1_player_data = self.players_df[self.players_df['player'] == t1_player].iloc[0]
                # Use proper column names based on our data structure
                t1_batting_rating = t1_player_data['strike_rate'] / 150 * 10 if 'strike_rate' in t1_player_data else t1_player_data['batting_strike_rate'] / 150 * 10  # Normalize to 0-10 scale
                
                # Handle economy rate with different possible column names
                if 'economy' in t1_player_data:
                    t1_bowling_rating = 10 - t1_player_data['economy'] / 10 * 10  # Lower economy is better
                elif 'bowling_economy' in t1_player_data:
                    t1_bowling_rating = 10 - t1_player_data['bowling_economy'] / 10 * 10
                else:
                    t1_bowling_rating = 5  # Default middle value
                
                for t2_player in team2_players:
                    t2_player_data = self.players_df[self.players_df['player'] == t2_player].iloc[0]
                    t2_batting_rating = t2_player_data['strike_rate'] / 150 * 10 if 'strike_rate' in t2_player_data else t2_player_data['batting_strike_rate'] / 150 * 10
                    
                    # Handle economy rate with different possible column names
                    if 'economy' in t2_player_data:
                        t2_bowling_rating = 10 - t2_player_data['economy'] / 10 * 10  # Lower economy is better
                    elif 'bowling_economy' in t2_player_data:
                        t2_bowling_rating = 10 - t2_player_data['bowling_economy'] / 10 * 10
                    else:
                        t2_bowling_rating = 5  # Default middle value
                    
                    # Calculate matchup scores
                    # Team1 batter vs Team2 bowler
                    t1_bat_vs_t2_bowl = t1_batting_rating - t2_bowling_rating
                    
                    # Team2 batter vs Team1 bowler
                    t2_bat_vs_t1_bowl = t2_batting_rating - t1_bowling_rating
                    
                    # Only include notable matchups
                    if abs(t1_bat_vs_t2_bowl) > 2 or abs(t2_bat_vs_t1_bowl) > 2:
                        # Determine if it's a batting or bowling advantage
                        if t1_bat_vs_t2_bowl > t2_bat_vs_t1_bowl:
                            advantage = 'batsman' if t1_bat_vs_t2_bowl > 0 else 'bowler'
                        else:
                            advantage = 'batsman' if t2_bat_vs_t1_bowl > 0 else 'bowler'
                        
                        # Create matchup data
                        matchups.append({
                            # Main data needed by the UI
                            'batsman': t1_player,
                            'batsman_team': team1,
                            'bowler': t2_player,
                            'bowler_team': team2,
                            'batsman_runs': t1_player_data['runs'],
                            'bowler_wickets': t2_player_data['wickets'],
                            'advantage': advantage,
                            
                            # Additional data for analysis
                            'batting_vs_bowling_score': t1_bat_vs_t2_bowl,
                            'batting_vs_bowling_details': [
                                f"{t1_player} batting strength: {t1_batting_rating:.1f}/10",
                                f"{t2_player} bowling strength: {t2_bowling_rating:.1f}/10"
                            ],
                            'reverse_matchup_score': t2_bat_vs_t1_bowl,
                            'reverse_matchup_details': [
                                f"{t2_player} batting strength: {t2_batting_rating:.1f}/10",
                                f"{t1_player} bowling strength: {t1_bowling_rating:.1f}/10"
                            ]
                        })
            
            # Sort by absolute matchup significance
            matchups.sort(key=lambda x: abs(x['batting_vs_bowling_score']) + 
                                        abs(x['reverse_matchup_score']), reverse=True)
            
            # Get top batsmen and bowlers for each team
            team1_data = self.players_df[self.players_df['team'] == team1]
            team2_data = self.players_df[self.players_df['team'] == team2]
            
            # Top batsmen are those with highest runs
            team1_key_batsmen = team1_data.sort_values('runs', ascending=False)['player'].tolist()[:3]
            team2_key_batsmen = team2_data.sort_values('runs', ascending=False)['player'].tolist()[:3]
            
            # Top bowlers are those with highest wickets
            team1_key_bowlers = team1_data.sort_values('wickets', ascending=False)['player'].tolist()[:3]
            team2_key_bowlers = team2_data.sort_values('wickets', ascending=False)['player'].tolist()[:3]
            
            return {
                'team1': team1,
                'team2': team2,
                'key_matchups': matchups[:5],  # Return top 5 most significant matchups
                'team1_key_batsmen': team1_key_batsmen,
                'team1_key_bowlers': team1_key_bowlers,
                'team2_key_batsmen': team2_key_batsmen,
                'team2_key_bowlers': team2_key_bowlers
            }
            
        except Exception as e:
            logger.error(f"Error analyzing matchups between {team1} and {team2}: {str(e)}")
            return {'error': str(e)}