import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.impute import SimpleImputer
import os
import logging
import json
from datetime import datetime

# ********************************************************************
# EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
# ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
# UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
# ********************************************************************

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self):
        # Update data directory path to be relative to the project root
        self.data_dir = os.path.join('data', 'cricket_data')
        self.processed_path = os.path.join(self.data_dir, 'processed', 'matches.csv')
        self.scaler = StandardScaler()
        self.team_encoder = LabelEncoder()
        self.venue_encoder = LabelEncoder()
        self.imputer = SimpleImputer(strategy='median')
        # Valid cricket playing nations
        self.valid_teams = {
            'India', 'Australia', 'England', 'South Africa', 'New Zealand', 
            'Pakistan', 'West Indies', 'Sri Lanka', 'Bangladesh', 'Afghanistan',
            'Zimbabwe', 'Ireland', 'Netherlands', 'Scotland', 'UAE', 
            'Nepal', 'Oman', 'Kenya', 'Canada', 'Namibia'
        }

        # Create processed directory if it doesn't exist
        os.makedirs(os.path.dirname(self.processed_path), exist_ok=True)

    def process_all_matches(self):
        """Process all match JSON files in the cricket_data directory with smart caching"""
        try:
            # Create processed directory if it doesn't exist
            processed_dir = os.path.join(self.data_dir, 'processed')
            os.makedirs(processed_dir, exist_ok=True)
            
            # Check if processed data already exists and is recent
            if os.path.exists(self.processed_path):
                try:
                    existing_df = pd.read_csv(self.processed_path)
                    if not existing_df.empty and len(existing_df) > 1000:  # Reasonable threshold
                        file_mod_time = os.path.getmtime(self.processed_path)
                        file_age_hours = (datetime.now().timestamp() - file_mod_time) / 3600
                        
                        # Use cached data if it's less than 24 hours old
                        if file_age_hours < 24:
                            logger.info(f"Using cached processed data ({len(existing_df)} matches, {file_age_hours:.1f} hours old)")
                            return existing_df
                        else:
                            logger.info(f"Cached data is {file_age_hours:.1f} hours old, reprocessing...")
                except Exception as e:
                    logger.warning(f"Error reading cached data: {e}, reprocessing...")

            logger.info(f"Created processed directory at {processed_dir}")

            processed_matches = []
            match_files = [f for f in os.listdir(self.data_dir) if f.endswith('.json')]
            logger.info(f"Found {len(match_files)} match files to process")

            if not match_files:
                raise ValueError("No match data files found in the cricket_data directory")

            for filename in match_files:
                try:
                    with open(os.path.join(self.data_dir, filename), 'r') as f:
                        match_data = json.load(f)

                    # Extract match info
                    info = match_data.get('info', {})
                    teams = info.get('teams', [])

                    # Validate teams
                    if not teams or len(teams) < 2 or not all(self._is_valid_team(team) for team in teams):
                        logger.warning(f"Skipping {filename}: Invalid team information")
                        continue

                    innings = match_data.get('innings', [])

                    # Basic match details
                    match_details = {
                        'match_id': filename.replace('.json', ''),
                        'date': info.get('dates', [None])[0],
                        'venue': info.get('venue', 'Unknown'),
                        'teams': teams,
                        'winner': info.get('outcome', {}).get('winner'),
                        'toss_winner': info.get('toss', {}).get('winner'),
                        'toss_decision': info.get('toss', {}).get('decision')
                    }

                    # Process innings data
                    if len(innings) >= 2:
                        first_innings = innings[0]
                        second_innings = innings[1]

                        team1 = match_details['teams'][0]
                        team2 = match_details['teams'][1]

                        # Calculate detailed statistics
                        match_stats = {
                            'team1': team1,
                            'team2': team2,
                            'team1_runs': self._calculate_runs(first_innings),
                            'team2_runs': self._calculate_runs(second_innings),
                            'team1_wickets': self._calculate_wickets(first_innings),
                            'team2_wickets': self._calculate_wickets(second_innings),
                            'team1_run_rate': self._calculate_run_rate(first_innings),
                            'team2_run_rate': self._calculate_run_rate(second_innings),
                            'team1_dot_balls': self._calculate_dot_balls(first_innings),
                            'team2_dot_balls': self._calculate_dot_balls(second_innings),
                            'team1_boundaries': self._calculate_boundaries(first_innings),
                            'team2_boundaries': self._calculate_boundaries(second_innings)
                        }

                        # Combine match details and stats
                        match_record = {**match_details, **match_stats}
                        processed_matches.append(match_record)
                        logger.info(f"Processed match {filename}")

                except Exception as e:
                    logger.error(f"Error processing match file {filename}: {str(e)}")
                    continue

            # Create DataFrame and save
            if processed_matches:
                df = pd.DataFrame(processed_matches)
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date', ascending=False)

                # Handle missing values and encode features
                df = self._handle_missing_values(df)
                df = self._encode_categorical_features(df)
                df = self._calculate_derived_statistics(df)
                df = self._add_advanced_features(df)

                # Save processed data
                df.to_csv(self.processed_path, index=False)
                logger.info(f"Saved {len(df)} processed matches to {self.processed_path}")
                return df
            else:
                raise ValueError("No matches were processed successfully")

        except Exception as e:
            logger.error(f"Error processing matches: {str(e)}")
            raise

    def _calculate_runs(self, innings):
        """Calculate total runs in an innings"""
        try:
            total_runs = 0
            for over in innings.get('overs', []):
                for delivery in over.get('deliveries', []):
                    if 'runs' in delivery:
                        total_runs += delivery['runs'].get('total', 0)
            return total_runs
        except Exception as e:
            logger.error(f"Error calculating runs: {str(e)}")
            return 0

    def _calculate_wickets(self, innings):
        """Calculate total wickets in an innings"""
        try:
            total_wickets = 0
            for over in innings.get('overs', []):
                for delivery in over.get('deliveries', []):
                    if 'wicket' in delivery:
                        total_wickets += 1
            return total_wickets
        except Exception as e:
            logger.error(f"Error calculating wickets: {str(e)}")
            return 0

    def _calculate_dot_balls(self, innings):
        """Calculate number of dot balls in an innings"""
        try:
            dot_balls = 0
            for over in innings.get('overs', []):
                for delivery in over.get('deliveries', []):
                    if delivery.get('runs', {}).get('total', 0) == 0:
                        dot_balls += 1
            return dot_balls
        except Exception as e:
            logger.error(f"Error calculating dot balls: {str(e)}")
            return 0

    def _calculate_boundaries(self, innings):
        """Calculate number of boundaries (4s and 6s) in an innings"""
        try:
            boundaries = 0
            for over in innings.get('overs', []):
                for delivery in over.get('deliveries', []):
                    runs = delivery.get('runs', {}).get('total', 0)
                    if runs in [4, 6]:
                        boundaries += 1
            return boundaries
        except Exception as e:
            logger.error(f"Error calculating boundaries: {str(e)}")
            return 0

    def _calculate_run_rate(self, innings):
        """Calculate run rate for an innings"""
        try:
            total_runs = self._calculate_runs(innings)
            num_overs = len(innings.get('overs', []))
            return total_runs / num_overs if num_overs > 0 else 0
        except Exception as e:
            logger.error(f"Error calculating run rate: {str(e)}")
            return 0

    def load_processed_data(self):
        """Load processed match data"""
        try:
            if os.path.exists(self.processed_path):
                df = pd.read_csv(self.processed_path)
                df['date'] = pd.to_datetime(df['date'])
                return df
            else:
                logger.warning("No processed data found. Processing match data...")
                return self.process_all_matches()
        except Exception as e:
            logger.error(f"Error loading processed data: {str(e)}")
            raise

    def _handle_missing_values(self, df):
        """Handle missing values using advanced techniques"""
        try:
            # Fill missing numerical values using median strategy
            numerical_columns = df.select_dtypes(include=[np.number]).columns
            if not numerical_columns.empty:
                df[numerical_columns] = self.imputer.fit_transform(df[numerical_columns])

            # Fill missing categorical values
            df['venue'] = df['venue'].fillna('Unknown')
            df['winner'] = df['winner'].fillna('No Result')
            df['toss_decision'] = df['toss_decision'].fillna('bat')
            df['toss_winner'] = df['toss_winner'].fillna('No Toss')
            # Remove season field as it's not used in our analysis
            if 'season' in df.columns:
                df = df.drop('season', axis=1)
            # Handle player_of_match field if it exists
            if 'player_of_match' in df.columns:
                df['player_of_match'] = df['player_of_match'].fillna('Unknown')
            else:
                df['player_of_match'] = 'Unknown'

            return df
        except Exception as e:
            logger.error(f"Error handling missing values: {str(e)}")
            return df

    def _encode_categorical_features(self, df):
        """Encode categorical variables"""
        try:
            # Save original values before encoding
            df['team1_original'] = df['team1'].copy()
            df['team2_original'] = df['team2'].copy()
            df['winner_original'] = df['winner'].copy()
            df['venue_original'] = df['venue'].copy()

            # Encode teams
            all_teams = sorted(list(set(
                list(df['team1'].unique()) +
                list(df['team2'].unique()) +
                list(df['winner'].unique())
            )))
            self.team_encoder.fit(all_teams)

            # Transform team-related columns
            df['team1_encoded'] = self.team_encoder.transform(df['team1'])
            df['team2_encoded'] = self.team_encoder.transform(df['team2'])
            df['winner_encoded'] = self.team_encoder.transform(df['winner'])

            # Encode venues
            self.venue_encoder.fit(df['venue'].unique())
            df['venue_encoded'] = self.venue_encoder.transform(df['venue'])

            return df
        except Exception as e:
            logger.error(f"Error encoding categorical features: {str(e)}")
            return df

    def _calculate_derived_statistics(self, df):
        """Calculate derived match statistics"""
        try:
            # Calculate run rates
            df['run_rate_team1'] = df['team1_runs'] / 20
            df['run_rate_team2'] = df['team2_runs'] / 20

            # Calculate wicket rates
            df['wicket_rate_team1'] = df['team1_wickets'] / 20
            df['wicket_rate_team2'] = df['team2_wickets'] / 20

            # Calculate boundary percentages
            df['boundary_rate_team1'] = df['team1_boundaries'] / (120 - df['team1_dot_balls'])
            df['boundary_rate_team2'] = df['team2_boundaries'] / (120 - df['team2_dot_balls'])

            # Calculate dot ball percentages
            df['dot_ball_percentage_team1'] = (df['team1_dot_balls'] / 120) * 100
            df['dot_ball_percentage_team2'] = (df['team2_dot_balls'] / 120) * 100

            return df
        except Exception as e:
            logger.error(f"Error calculating derived statistics: {str(e)}")
            return df

    def _add_advanced_features(self, df):
        """Add advanced features for better prediction"""
        try:
            # Calculate match outcome (1 if team1 won, 0 if team2 won)
            df['match_outcome'] = (df['winner_original'] == df['team1_original']).astype(int)

            # Calculate relative performance metrics
            df['run_rate_difference'] = df['run_rate_team1'] - df['run_rate_team2']
            df['wicket_preservation'] = df['team1_wickets'] - df['team2_wickets']
            df['boundary_dominance'] = df['boundary_rate_team1'] - df['boundary_rate_team2']
            df['dot_ball_pressure'] = df['dot_ball_percentage_team2'] - df['dot_ball_percentage_team1']

            # Add toss advantage feature
            df['toss_advantage'] = (df['toss_winner'] == df['winner']).astype(int)

            # Calculate team momentum (based on recent form)
            df = self._add_team_momentum(df)

            return df
        except Exception as e:
            logger.error(f"Error adding advanced features: {str(e)}")
            return df

    def _add_team_momentum(self, df):
        """Calculate team momentum based on recent performance"""
        try:
            # Sort matches by date
            df = df.sort_values('date')

            # Calculate rolling win rate for each team
            for team in df['team1_original'].unique():
                team_matches = df[
                    (df['team1_original'] == team) | 
                    (df['team2_original'] == team)
                ].copy()

                # Calculate wins
                team_matches['team_won'] = (
                    (team_matches['team1_original'] == team) & 
                    (team_matches['winner_original'] == team) |
                    (team_matches['team2_original'] == team) & 
                    (team_matches['winner_original'] == team)
                ).astype(int)

                # Calculate 5-match rolling win rate
                rolling_form = team_matches['team_won'].rolling(window=5, min_periods=1).mean()

                # Update momentum in main dataframe
                df.loc[df['team1_original'] == team, 'team1_momentum'] = rolling_form
                df.loc[df['team2_original'] == team, 'team2_momentum'] = rolling_form

            # Fill NaN values with 0.5 (neutral momentum)
            df['team1_momentum'] = df['team1_momentum'].fillna(0.5)
            df['team2_momentum'] = df['team2_momentum'].fillna(0.5)

            return df
        except Exception as e:
            logger.error(f"Error calculating team momentum: {str(e)}")
            return df

    def _is_valid_team(self, team):
        """Check if a team is a valid cricket playing nation"""
        return team in self.valid_teams