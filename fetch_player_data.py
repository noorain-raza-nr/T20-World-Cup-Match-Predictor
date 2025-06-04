import requests
import pandas as pd
import json
import os
import logging
import time
import zipfile
import io
import yaml
from datetime import datetime
from typing import Dict, List, Any

# ********************************************************************
# EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
# ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
# UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
# ********************************************************************

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CricketPlayerDataFetcher:
    """
    Fetches real and updated player data from cricsheet.org
    and creates a comprehensive player database.
    """
    
    def __init__(self):
        self.cricsheet_base_url = "https://cricsheet.org/downloads"
        self.t20_data_url = f"{self.cricsheet_base_url}/t20s_json.zip"
        self.cache_dir = 'data/cricket_data/raw/'
        self.output_dir = 'data/cricket_data/processed/'
        os.makedirs(self.cache_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)
        self.player_data_path = f"{self.output_dir}player_performances.csv"
        
        # List of T20 cricket playing nations
        self.t20_teams = [
            "India", "Australia", "England", "New Zealand", "Pakistan", 
            "South Africa", "West Indies", "Sri Lanka", "Bangladesh", 
            "Afghanistan", "Ireland", "Zimbabwe", "Scotland", "Netherlands"
        ]
        
        # Name normalization mapping (cricsheet uses different names sometimes)
        self.team_name_map = {
            "australia": "Australia",
            "india": "India", 
            "england": "England",
            "new zealand": "New Zealand",
            "pakistan": "Pakistan",
            "south africa": "South Africa",
            "west indies": "West Indies",
            "sri lanka": "Sri Lanka",
            "bangladesh": "Bangladesh",
            "afghanistan": "Afghanistan",
            "ireland": "Ireland",
            "zimbabwe": "Zimbabwe",
            "scotland": "Scotland",
            "netherlands": "Netherlands"
        }
        
    def fetch_player_data(self):
        """
        Fetch real player data from cricsheet.org T20 match data with smart caching.
        
        This downloads T20 match data from cricsheet.org and processes it to extract 
        comprehensive player statistics.
        """
        logger.info("Starting player data extraction from cricsheet.org...")
        
        # Check if cached data exists and is recent enough
        if os.path.exists(self.player_data_path):
            try:
                file_mod_time = os.path.getmtime(self.player_data_path)
                file_age_hours = (time.time() - file_mod_time) / 3600
                existing_df = pd.read_csv(self.player_data_path)
                
                # Use cached data if it's less than 24 hours old and has reasonable amount of data
                if file_age_hours < 24 and not existing_df.empty and len(existing_df) > 500:
                    logger.info(f"Using cached player data ({len(existing_df)} players, {file_age_hours:.1f} hours old)")
                    return existing_df
                else:
                    logger.info(f"Cached data is {file_age_hours:.1f} hours old or insufficient, fetching fresh data from cricsheet.org")
            except Exception as e:
                logger.warning(f"Error reading cached player data: {e}, fetching fresh data...")
                
        # Download and process T20 match data
        try:
            # Download T20 data
            t20_data = self._download_t20_data()
            
            # Extract player statistics
            player_stats = self._extract_player_stats(t20_data)
            
            # Convert to DataFrame
            players_df = pd.DataFrame(player_stats)
            
            # Process player roles based on their stats
            players_df = self._determine_player_roles(players_df)
            
            # Save to CSV
            players_df.to_csv(self.player_data_path, index=False)
            logger.info(f"Saved processed player data for {len(players_df)} players to {self.player_data_path}")
            
            return players_df
            
        except Exception as e:
            logger.error(f"Error processing cricsheet data: {str(e)}")
            # Do not fall back to generated data, instead raise the error to inform user
            logger.error("Unable to fetch real player data from cricsheet.org. Please check your internet connection or try again later.")
            # Return any existing data we have, even if it's old
            if os.path.exists(self.player_data_path):
                logger.info("Using existing data despite age as a fallback")
                return pd.read_csv(self.player_data_path)
            else:
                # If we have no data at all, raise the error
                raise RuntimeError("Failed to fetch real cricket data and no cached data available.")
    
    def _download_t20_data(self):
        """Download and extract T20 match data from cricsheet.org."""
        logger.info(f"Downloading T20 match data from {self.t20_data_url}")
        
        try:
            # Download zip file
            response = requests.get(self.t20_data_url)
            response.raise_for_status()
            
            # Extract zip content
            match_files = []
            with zipfile.ZipFile(io.BytesIO(response.content)) as zip_ref:
                # Process only international T20 matches (not all T20s)
                for filename in zip_ref.namelist():
                    if filename.endswith('.json'):
                        try:
                            with zip_ref.open(filename) as match_file:
                                match_data = json.load(match_file)
                                # Filter for international matches only
                                if self._is_international_t20(match_data):
                                    match_files.append(match_data)
                                    # Limit to recent matches (last 500) to avoid processing too much data
                                    if len(match_files) >= 500:
                                        break
                        except Exception as e:
                            logger.warning(f"Error processing match file {filename}: {str(e)}")
                            continue
            
            logger.info(f"Downloaded and extracted {len(match_files)} T20 international match files")
            return match_files
            
        except Exception as e:
            logger.error(f"Error downloading T20 data: {str(e)}")
            raise
    
    def _is_international_t20(self, match_data):
        """Check if a match is an international T20 between major teams."""
        if 'info' not in match_data:
            return False
            
        info = match_data['info']
        
        # Check if match_type is T20
        if 'match_type' not in info or info['match_type'] != 'T20':
            return False
            
        # Check if both teams are in our list of major teams
        if 'teams' not in info or len(info['teams']) != 2:
            return False
            
        team1 = info['teams'][0].lower()
        team2 = info['teams'][1].lower()
        
        # Normalize team names
        team1 = self.team_name_map.get(team1, team1.title())
        team2 = self.team_name_map.get(team2, team2.title())
        
        is_team1_major = any(major_team.lower() in team1.lower() for major_team in self.t20_teams)
        is_team2_major = any(major_team.lower() in team2.lower() for major_team in self.t20_teams)
        
        return is_team1_major and is_team2_major
    
    def _extract_player_stats(self, match_files):
        """Extract player statistics from multiple match files."""
        logger.info("Extracting player statistics from match data...")
        
        # Dictionary to track player statistics
        player_stats = {}
        
        # Process each match file
        for match_data in match_files:
            try:
                # Get match info
                info = match_data.get('info', {})
                teams = info.get('teams', [])
                if len(teams) != 2:
                    continue
                    
                # Normalize team names
                team1 = teams[0].lower()
                team2 = teams[1].lower()
                team1 = self.team_name_map.get(team1, team1.title())
                team2 = self.team_name_map.get(team2, team2.title())
                
                # Extract player info for each team
                players = info.get('players', {})
                team1_players = players.get(teams[0], [])
                team2_players = players.get(teams[1], [])
                
                # Process innings data
                innings_data = match_data.get('innings', [])
                for innings in innings_data:
                    if 'overs' not in innings:
                        continue
                        
                    # Determine batting and bowling teams
                    batting_team_key = innings.get('team', '')
                    if batting_team_key.lower() == teams[0].lower():
                        batting_team = team1
                        bowling_team = team2
                    else:
                        batting_team = team2
                        bowling_team = team1
                    
                    # Process each over
                    for over in innings.get('overs', []):
                        # Process each delivery
                        for delivery in over.get('deliveries', []):
                            batter = delivery.get('batter', '')
                            bowler = delivery.get('bowler', '')
                            
                            # Initialize player records if needed
                            for player, team in [(batter, batting_team), (bowler, bowling_team)]:
                                if player and player not in player_stats:
                                    player_stats[player] = {
                                        'player': player,
                                        'team': team,
                                        'matches_played': 0,
                                        'innings_batted': 0,
                                        'innings_bowled': 0,
                                        'batting_runs': 0,
                                        'balls_faced': 0,
                                        'fours_hit': 0,
                                        'sixes_hit': 0,
                                        'bowling_wickets': 0,
                                        'balls_bowled': 0,
                                        'runs_conceded': 0,
                                        'matches': set()  # Track unique matches
                                    }
                                    
                            # Update batter stats
                            if batter in player_stats:
                                # Add match to player's list of matches
                                player_stats[batter]['matches'].add(str(info.get('dates', ['unknown'])[0]))
                                
                                # Update batting stats
                                runs = delivery.get('runs', {}).get('batter', 0)
                                player_stats[batter]['batting_runs'] += runs
                                player_stats[batter]['balls_faced'] += 1
                                
                                # Count boundaries
                                if runs == 4:
                                    player_stats[batter]['fours_hit'] += 1
                                elif runs == 6:
                                    player_stats[batter]['sixes_hit'] += 1
                            
                            # Update bowler stats
                            if bowler in player_stats:
                                # Add match to player's list of matches
                                player_stats[bowler]['matches'].add(str(info.get('dates', ['unknown'])[0]))
                                
                                # Update bowling stats
                                player_stats[bowler]['balls_bowled'] += 1
                                player_stats[bowler]['runs_conceded'] += delivery.get('runs', {}).get('total', 0)
                                
                                # Check for wickets
                                if 'wickets' in delivery:
                                    player_stats[bowler]['bowling_wickets'] += len(delivery['wickets'])
            
            except Exception as e:
                logger.warning(f"Error processing match: {str(e)}")
                continue
        
        # Convert to list and calculate derived statistics
        processed_stats = []
        for player, stats in player_stats.items():
            # Convert match set to count
            stats['matches_played'] = len(stats['matches'])
            del stats['matches']  # Remove the set of match dates
            
            # Calculate derived statistics
            # Batting statistics
            balls_faced = max(stats['balls_faced'], 1)  # Avoid division by zero
            stats['batting_average'] = stats['batting_runs'] / max(stats['innings_batted'], 1)
            stats['batting_strike_rate'] = (stats['batting_runs'] / balls_faced) * 100
            
            # Bowling statistics
            balls_bowled = max(stats['balls_bowled'], 1)  # Avoid division by zero
            overs_bowled = balls_bowled / 6  # 6 balls per over
            stats['bowling_economy'] = stats['runs_conceded'] / max(overs_bowled, 0.1)
            stats['bowling_average'] = stats['runs_conceded'] / max(stats['bowling_wickets'], 1)
            
            processed_stats.append(stats)
        
        logger.info(f"Extracted statistics for {len(processed_stats)} players")
        return processed_stats
    
    def _determine_player_roles(self, players_df):
        """Determine player roles based on their statistics."""
        logger.info("Determining player roles based on statistics...")
        
        # ********************************************************************
        # EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
        # ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
        # UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
        # ********************************************************************
        
        # Define role determination rules
        def get_role(row):
            # For players with significant bowling
            if row['bowling_wickets'] > 10 and row['balls_bowled'] > 120:
                if row['batting_runs'] > 300 and row['batting_strike_rate'] > 120:
                    return "All-rounder"
                else:
                    return "Bowler"
            # For players with significant batting
            elif row['batting_runs'] > 200 and row['balls_faced'] > 150:
                if row['bowling_wickets'] > 5 and row['balls_bowled'] > 60:
                    return "All-rounder"
                else:
                    return "Batsman"
            # Default for players with minimal stats
            else:
                # If more bowling than batting
                if row['balls_bowled'] > row['balls_faced']:
                    return "Bowler"
                else:
                    return "Batsman"
        
        # Apply the role determination function
        players_df['role'] = players_df.apply(get_role, axis=1)
        
        # Remove columns we don't need in the final output
        columns_to_keep = [
            'player', 'team', 'role', 'matches_played', 
            'batting_runs', 'batting_average', 'batting_strike_rate',
            'bowling_wickets', 'bowling_economy', 'bowling_average'
        ]
        
        players_df = players_df[columns_to_keep]
        
        return players_df
    

if __name__ == "__main__":
    # Simple execution test
    fetcher = CricketPlayerDataFetcher()
    player_data = fetcher.fetch_player_data()
    print(f"Fetched data for {len(player_data)} players")
    print(f"Sample data: {player_data.head()}")

# ********************************************************************
# EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
# ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
# UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
# ********************************************************************
