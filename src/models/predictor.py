import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
import logging
from datetime import datetime
from .model import CricketPredictor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MatchPredictor:
    def __init__(self, matches_df):
        self.matches_df = matches_df
        self.model = CricketPredictor()
        self.scaler = StandardScaler()
        self._prepare_model()

    def _prepare_model(self):
        """Train the model with enhanced features, using cache when possible"""
        try:
            # Check if model is already trained (loaded from cache)
            if hasattr(self.model, 'model') and self.model.model is not None:
                # Model was loaded from cache, skip training
                logger.info("Using cached trained model, skipping training")
                return

            # Prepare features and labels
            X, y = self._prepare_features()
            logger.info(f"Prepared {len(X)} samples for training")

            # Train the model
            self.model.train(X, y)
            logger.info("Model training completed successfully")

        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise

    def _prepare_features(self):
        """Prepare features for model training with enhanced statistics"""
        try:
            # Calculate team statistics
            team_stats = {}
            for team in self.matches_df['team1_original'].unique():
                team_matches = self.matches_df[
                    (self.matches_df['team1_original'] == team) | 
                    (self.matches_df['team2_original'] == team)
                ].sort_values('date', ascending=False)

                total_matches = len(team_matches)
                if total_matches == 0:
                    continue

                wins = len(team_matches[team_matches['winner_original'] == team])
                win_rate = wins / total_matches

                team_stats[team] = {
                    'win_rate': win_rate,
                    'momentum': team_matches.iloc[0].get(f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_momentum", win_rate),
                    'avg_runs': team_matches[f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_runs"].mean(),
                    'avg_wickets': team_matches[f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_wickets"].mean(),
                    'boundary_rate': team_matches[f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_boundaries"].mean(),
                    'dot_ball_rate': team_matches[f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_dot_balls"].mean()
                }

            # Calculate derived statistics for the matches DataFrame
            self.matches_df['run_rate_difference'] = (self.matches_df['team1_runs'] / 20) - (self.matches_df['team2_runs'] / 20)
            self.matches_df['wicket_preservation'] = self.matches_df['team1_wickets'] - self.matches_df['team2_wickets']
            self.matches_df['boundary_dominance'] = (self.matches_df['team1_boundaries'] / (120 - self.matches_df['team1_dot_balls'])) - (self.matches_df['team2_boundaries'] / (120 - self.matches_df['team2_dot_balls']))
            self.matches_df['dot_ball_pressure'] = (self.matches_df['team2_dot_balls'] / 120) - (self.matches_df['team1_dot_balls'] / 120)

            # Prepare feature matrix
            features = []
            labels = []

            for _, match in self.matches_df.iterrows():
                if match['team1_original'] not in team_stats or match['team2_original'] not in team_stats:
                    continue

                team1_stat = team_stats[match['team1_original']]
                team2_stat = team_stats[match['team2_original']]

                feature_vector = [
                    team1_stat['win_rate'],
                    team2_stat['win_rate'],
                    team1_stat['momentum'],
                    team2_stat['momentum'],
                    team1_stat['avg_runs'],
                    team2_stat['avg_runs'],
                    team1_stat['avg_wickets'],
                    team2_stat['avg_wickets'],
                    team1_stat['boundary_rate'],
                    team2_stat['boundary_rate'],
                    team1_stat['dot_ball_rate'],
                    team2_stat['dot_ball_rate'],
                    match['run_rate_difference'],
                    match['wicket_preservation'],
                    match['boundary_dominance'],
                    match['dot_ball_pressure'],
                    match.get('toss_advantage', 0.5)  # Default to neutral if not available
                ]

                features.append(feature_vector)
                labels.append(1 if match['winner_original'] == match['team1_original'] else 0)

            return pd.DataFrame(features), np.array(labels)

        except Exception as e:
            logger.error(f"Error preparing features: {str(e)}")
            raise

    def predict_match(self, team1, team2, venue=None):
        """Predict match outcome with enhanced statistics"""
        try:
            # Get team statistics
            team1_stats = self._get_team_stats(team1)
            team2_stats = self._get_team_stats(team2)

            # Create feature vector with all enhanced metrics
            feature_vector = pd.DataFrame([
                [
                    team1_stats['win_rate'],
                    team2_stats['win_rate'],
                    team1_stats['momentum'],
                    team2_stats['momentum'],
                    team1_stats['avg_runs'],
                    team2_stats['avg_runs'],
                    team1_stats['avg_wickets'],
                    team2_stats['avg_wickets'],
                    team1_stats['boundary_rate'],
                    team2_stats['boundary_rate'],
                    team1_stats['dot_ball_rate'],
                    team2_stats['dot_ball_rate'],
                    team1_stats['avg_runs'] - team2_stats['avg_runs'],  # run_rate_difference
                    team1_stats['avg_wickets'] - team2_stats['avg_wickets'],  # wicket_preservation
                    team1_stats['boundary_rate'] - team2_stats['boundary_rate'],  # boundary_dominance
                    team2_stats['dot_ball_rate'] - team1_stats['dot_ball_rate'],  # dot_ball_pressure
                    0.5  # toss_advantage (neutral when predicting)
                ]
            ])

            # Get prediction
            prediction = self.model.predict_match(feature_vector)

            return prediction

        except Exception as e:
            logger.error(f"Error predicting match: {str(e)}")
            return {
                'team1_probability': 0.5,
                'team2_probability': 0.5,
                'confidence': 0.0
            }

    def predict_live_match(self, match_situation):
        """Predict live match outcome with enhanced statistics"""
        try:
            # Extract match situation parameters
            batting_team = match_situation['batting_team']
            bowling_team = match_situation['bowling_team']
            current_over = match_situation['current_over']
            runs_scored = match_situation['runs_scored']
            wickets_lost = match_situation['wickets_lost']
            run_rate = match_situation['run_rate']
            target = match_situation['target']
            required_rate = match_situation['required_rate']

            # Get base prediction
            base_prediction = self.predict_match(batting_team, bowling_team)

            # Adjust probabilities based on match situation
            win_probability = base_prediction['team1_probability']
            projected_score = 0

            if target > 0:  # Team is chasing
                remaining_overs = 20.0 - current_over
                required_runs = target - runs_scored

                if remaining_overs > 0:
                    required_rate_actual = required_runs / remaining_overs
                    chase_difficulty = required_rate_actual / run_rate if run_rate > 0 else float('inf')

                    # Adjust win probability based on chase difficulty
                    win_probability *= (1 / chase_difficulty) if chase_difficulty > 0 else 0
                    win_probability = max(0, min(1, win_probability))  # Ensure probability is between 0 and 1

            else:  # Team is batting first
                # Project final score
                current_run_rate = runs_scored / current_over if current_over > 0 else 0
                remaining_overs = 20.0 - current_over
                projected_score = runs_scored + (current_run_rate * remaining_overs)

                # Adjust for conditions
                if match_situation['pitch_condition'] == 'Batting Friendly':
                    projected_score *= 1.1
                elif match_situation['pitch_condition'] == 'Bowling Friendly':
                    projected_score *= 0.9

                if match_situation['weather'] in ['Rain', 'Cloudy']:
                    projected_score *= 0.95

            # Calculate key factors affecting prediction
            key_factors = []
            if wickets_lost > 6:
                key_factors.append("High number of wickets lost affecting projected score")
            if target > 0 and required_rate > 12:
                key_factors.append("High required run rate impacting chase probability")
            if match_situation['dew_factor'] > 7:
                key_factors.append("Significant dew factor favoring batting side")

            # Prepare final prediction
            prediction = {
                'win_probability': win_probability,
                'projected_score': int(projected_score) if projected_score > 0 else None,
                'confidence': base_prediction['confidence_score'],
                'key_factors': key_factors
            }

            if target > 0:
                prediction['chase_probability'] = 1 / (1 + np.exp(0.1 * (required_rate - run_rate)))

            return prediction

        except Exception as e:
            logger.error(f"Error in live match prediction: {str(e)}")
            return {
                'win_probability': 0.5,
                'projected_score': 0,
                'confidence': 0.0,
                'key_factors': ["Error in prediction calculation"]
            }

    def _get_team_stats(self, team):
        """Get comprehensive team statistics"""
        try:
            team_matches = self.matches_df[
                (self.matches_df['team1_original'] == team) | 
                (self.matches_df['team2_original'] == team)
            ].sort_values('date', ascending=False)

            total_matches = len(team_matches)
            if total_matches == 0:
                return {
                    'win_rate': 0.5,
                    'momentum': 0.5,
                    'avg_runs': 0,
                    'avg_wickets': 0,
                    'boundary_rate': 0,
                    'dot_ball_rate': 0
                }

            # Calculate win rate
            wins = len(team_matches[team_matches['winner_original'] == team])
            win_rate = wins / total_matches

            # Get momentum from recent matches
            momentum = team_matches.iloc[0].get(f"{'team1' if team_matches.iloc[0]['team1_original'] == team else 'team2'}_momentum", win_rate)

            # Calculate averages
            team1_matches = team_matches[team_matches['team1_original'] == team]
            team2_matches = team_matches[team_matches['team2_original'] == team]

            avg_runs = (
                team1_matches['team1_runs'].mean() if not team1_matches.empty else 0 +
                team2_matches['team2_runs'].mean() if not team2_matches.empty else 0
            ) / 2

            avg_wickets = (
                team1_matches['team1_wickets'].mean() if not team1_matches.empty else 0 +
                team2_matches['team2_wickets'].mean() if not team2_matches.empty else 0
            ) / 2

            boundary_rate = (
                team1_matches['team1_boundaries'].mean() if not team1_matches.empty else 0 +
                team2_matches['team2_boundaries'].mean() if not team2_matches.empty else 0
            ) / 2

            dot_ball_rate = (
                team1_matches['team1_dot_balls'].mean() if not team1_matches.empty else 0 +
                team2_matches['team2_dot_balls'].mean() if not team2_matches.empty else 0
            ) / 2

            return {
                'win_rate': win_rate,
                'momentum': momentum,
                'avg_runs': avg_runs,
                'avg_wickets': avg_wickets,
                'boundary_rate': boundary_rate,
                'dot_ball_rate': dot_ball_rate
            }

        except Exception as e:
            logger.error(f"Error getting team stats for {team}: {str(e)}")
            return {
                'win_rate': 0.5,
                'momentum': 0.5,
                'avg_runs': 0,
                'avg_wickets': 0,
                'boundary_rate': 0,
                'dot_ball_rate': 0
            }

    def get_recent_form(self, team1, team2):
        """Get recent form for both teams"""
        try:
            recent_form = {}

            for team in [team1, team2]:
                team_matches = self.matches_df[
                    (self.matches_df['team1_original'] == team) | 
                    (self.matches_df['team2_original'] == team)
                ].sort_values('date', ascending=False).head(5)

                form = []
                for _, match in team_matches.iterrows():
                    result = 'W' if match['winner_original'] == team else 'L'
                    opponent = match['team2_original'] if match['team1_original'] == team else match['team1_original']
                    form.append({
                        'result': result,
                        'opponent': opponent,
                        'venue': match['venue_original']
                    })

                recent_form[team] = form

            return recent_form

        except Exception as e:
            logger.error(f"Error getting recent form: {str(e)}")
            return {team1: [], team2: []}

    def get_head_to_head_analysis(self, team1, team2):
        """Get detailed head-to-head analysis between two teams"""
        try:
            h2h_matches = self.matches_df[
                ((self.matches_df['team1_original'] == team1) & (self.matches_df['team2_original'] == team2)) |
                ((self.matches_df['team1_original'] == team2) & (self.matches_df['team2_original'] == team1))
            ].sort_values('date', ascending=False)

            if len(h2h_matches) == 0:
                return {
                    'total_matches': 0,
                    'head_to_head_stats': None,
                    'recent_encounters': []
                }

            # Calculate overall statistics
            team1_wins = len(h2h_matches[h2h_matches['winner_original'] == team1])
            team2_wins = len(h2h_matches[h2h_matches['winner_original'] == team2])

            # Calculate average scores
            team1_batting_first = h2h_matches[h2h_matches['team1_original'] == team1]
            team1_batting_second = h2h_matches[h2h_matches['team2_original'] == team1]

            team1_avg_score = (
                team1_batting_first['team1_runs'].mean() if not team1_batting_first.empty else 0 +
                team1_batting_second['team2_runs'].mean() if not team1_batting_second.empty else 0
            ) / 2

            team2_avg_score = (
                h2h_matches[h2h_matches['team1_original'] == team2]['team1_runs'].mean() if not h2h_matches[h2h_matches['team1_original'] == team2].empty else 0 +
                h2h_matches[h2h_matches['team2_original'] == team2]['team2_runs'].mean() if not h2h_matches[h2h_matches['team2_original'] == team2].empty else 0
            ) / 2

            # Get recent encounters (last 5 matches) with safe dictionary access
            recent_encounters = []
            for _, match in h2h_matches.head(5).iterrows():
                # Handle date formatting safely
                date_str = match['date']
                if hasattr(date_str, 'strftime'):
                    formatted_date = date_str.strftime('%Y-%m-%d')
                else:
                    formatted_date = str(date_str)[:10]  # Take first 10 chars if already string
                
                encounter = {
                    'date': formatted_date,
                    'venue': match.get('venue_original', 'Unknown'),
                    'winner': match.get('winner_original', 'No Result'),
                    'team1_score': f"{match.get('team1_runs', 0)}/{match.get('team1_wickets', 0)}",
                    'team2_score': f"{match.get('team2_runs', 0)}/{match.get('team2_wickets', 0)}",
                    'toss_winner': match.get('toss_winner', 'No Toss'),
                    'toss_decision': match.get('toss_decision', 'bat')
                }
                recent_encounters.append(encounter)

            # Calculate venue-wise performance
            venue_stats = {}
            for venue in h2h_matches['venue_original'].unique():
                venue_matches = h2h_matches[h2h_matches['venue_original'] == venue]
                team1_venue_wins = len(venue_matches[venue_matches['winner_original'] == team1])
                venue_stats[venue] = {
                    'matches': len(venue_matches),
                    f'{team1}_wins': team1_venue_wins,
                    f'{team2}_wins': len(venue_matches) - team1_venue_wins
                }

            return {
                'total_matches': len(h2h_matches),
                'head_to_head_stats': {
                    f'{team1}_wins': team1_wins,
                    f'{team2}_wins': team2_wins,
                    'no_results': len(h2h_matches) - (team1_wins + team2_wins),
                    f'{team1}_avg_score': round(team1_avg_score, 2),
                    f'{team2}_avg_score': round(team2_avg_score, 2)
                },
                'recent_encounters': recent_encounters,
                'venue_stats': venue_stats
            }

        except Exception as e:
            logger.error(f"Error getting head-to-head analysis: {str(e)}")
            return {
                'total_matches': 0,
                'head_to_head_stats': None,
                'recent_encounters': []
            }