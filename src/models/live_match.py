"""
Live Match Module for T20 Cricket Predictor
Integrates with Cricket API to fetch live match data and predict winners
"""

import requests
import json
import logging
import os
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

logger = logging.getLogger(__name__)

class LiveMatchPredictor:
    """
    Class for fetching live match data and predicting winners using real cricket API
    """
    
    def __init__(self, predictor, api_key: str = None):
        """
        Initialize live match predictor with cricket API integration
        
        Args:
            predictor: MatchPredictor instance for making predictions
            api_key: Cricket API key for fetching live match data (optional, uses .env if not provided)
        """
        self.predictor = predictor
        self.api_key = api_key or os.getenv('CRICKET_API_KEY')
        self.base_url = "https://api.cricapi.com/v1"
        
    def get_live_matches(self) -> List[Dict[str, Any]]:
        """
        Fetch current live matches from Cricket API
        
        Returns:
            List of live match data dictionaries
        """
        try:
            url = f"{self.base_url}/currentMatches?apikey={self.api_key}&offset=0"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    matches = data.get('data', [])
                    
                    # Filter for T20 matches only
                    t20_matches = []
                    for match in matches:
                        match_type = match.get('matchType', '').lower()
                        if 't20' in match_type or 'twenty20' in match_type:
                            t20_matches.append(match)
                    
                    logger.info(f"Fetched {len(t20_matches)} live T20 matches")
                    return t20_matches
                else:
                    logger.error(f"API returned error: {data.get('status')}")
                    return []
            else:
                logger.error(f"API request failed with status code: {response.status_code}")
                return []
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching live matches: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return []
    
    def get_match_details(self, match_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific match
        
        Args:
            match_id: Unique identifier for the match
            
        Returns:
            Detailed match information dictionary
        """
        try:
            url = f"{self.base_url}/match_info?apikey={self.api_key}&id={match_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return data.get('data', {})
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching match details for {match_id}: {str(e)}")
            return None
    
    def predict_live_match_winner(self, match_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict the winner of a live match using match data
        
        Args:
            match_data: Live match data from API
            
        Returns:
            Prediction results with probabilities and analysis
        """
        try:
            # Extract team names
            teams = match_data.get('teams', [])
            if len(teams) < 2:
                return {"error": "Insufficient team data"}
            
            team1 = teams[0]
            team2 = teams[1]
            
            # Get venue information
            venue = match_data.get('venue', 'Unknown')
            
            # Check if match is in progress
            status = match_data.get('status', '').lower()
            match_started = match_data.get('matchStarted', False)
            match_ended = match_data.get('matchEnded', False)
            
            # Base prediction using pre-match model
            base_prediction = self.predictor.predict_match(team1, team2, venue)
            
            # If match is live, try to get current score and adjust prediction
            if match_started and not match_ended:
                live_prediction = self._predict_from_live_situation(match_data, base_prediction)
                return live_prediction
            else:
                # Return pre-match prediction
                return {
                    "match_id": match_data.get('id', 'unknown'),
                    "team1": team1,
                    "team2": team2,
                    "venue": venue,
                    "status": status,
                    "match_started": match_started,
                    "match_ended": match_ended,
                    "prediction_type": "pre_match",
                    "team1_win_probability": base_prediction.get('team1_probability', 0.5),
                    "team2_win_probability": base_prediction.get('team2_probability', 0.5),
                    "confidence": base_prediction.get('confidence', 0.5),
                    "predicted_winner": team1 if base_prediction.get('team1_probability', 0.5) > 0.5 else team2,
                    "key_factors": base_prediction.get('key_factors', [])
                }
                
        except Exception as e:
            logger.error(f"Error predicting match winner: {str(e)}")
            return {"error": str(e)}
    
    def _predict_from_live_situation(self, match_data: Dict[str, Any], base_prediction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Adjust prediction based on live match situation
        
        Args:
            match_data: Live match data
            base_prediction: Base pre-match prediction
            
        Returns:
            Updated prediction with live adjustments
        """
        try:
            teams = match_data.get('teams', [])
            team1, team2 = teams[0], teams[1]
            
            # Get current score information
            score = match_data.get('score', [])
            current_innings = len(score)
            
            # Base probabilities
            team1_prob = base_prediction.get('team1_probability', 0.5)
            team2_prob = base_prediction.get('team2_probability', 0.5)
            
            # Adjust probabilities based on current match situation
            if current_innings > 0:
                # Get latest innings data
                latest_score = score[-1] if score else {}
                
                runs = latest_score.get('r', 0)
                wickets = latest_score.get('w', 0)
                overs = latest_score.get('o', 0)
                
                # Calculate run rate
                current_run_rate = runs / max(overs, 0.1) if overs > 0 else 0
                
                # Simple adjustment based on performance
                if current_innings == 1:
                    # First innings - adjust based on scoring rate
                    if current_run_rate > 8.0:  # Good scoring rate
                        batting_team = latest_score.get('inning', '').split()[0]
                        if batting_team == team1:
                            team1_prob = min(0.8, team1_prob + 0.1)
                            team2_prob = 1 - team1_prob
                        elif batting_team == team2:
                            team2_prob = min(0.8, team2_prob + 0.1)
                            team1_prob = 1 - team2_prob
                    elif current_run_rate < 6.0:  # Poor scoring rate
                        batting_team = latest_score.get('inning', '').split()[0]
                        if batting_team == team1:
                            team1_prob = max(0.2, team1_prob - 0.1)
                            team2_prob = 1 - team1_prob
                        elif batting_team == team2:
                            team2_prob = max(0.2, team2_prob - 0.1)
                            team1_prob = 1 - team2_prob
                
                elif current_innings == 2:
                    # Second innings - more complex calculation based on target
                    if len(score) >= 2:
                        first_innings = score[0]
                        second_innings = score[1]
                        
                        target = first_innings.get('r', 0) + 1
                        current_score = second_innings.get('r', 0)
                        current_wickets = second_innings.get('w', 0)
                        current_overs = second_innings.get('o', 0)
                        
                        # Calculate required run rate
                        remaining_runs = target - current_score
                        remaining_overs = 20 - current_overs
                        required_run_rate = remaining_runs / max(remaining_overs, 0.1) if remaining_overs > 0 else 0
                        
                        # Adjust probabilities based on chase situation
                        chasing_team = second_innings.get('inning', '').split()[0]
                        
                        if required_run_rate < 6.0:  # Easy chase
                            if chasing_team == team1:
                                team1_prob = min(0.85, 0.7)
                                team2_prob = 1 - team1_prob
                            elif chasing_team == team2:
                                team2_prob = min(0.85, 0.7)
                                team1_prob = 1 - team2_prob
                        elif required_run_rate > 12.0:  # Very difficult chase
                            if chasing_team == team1:
                                team1_prob = max(0.15, 0.3)
                                team2_prob = 1 - team1_prob
                            elif chasing_team == team2:
                                team2_prob = max(0.15, 0.3)
                                team1_prob = 1 - team2_prob
            
            return {
                "match_id": match_data.get('id', 'unknown'),
                "team1": team1,
                "team2": team2,
                "venue": match_data.get('venue', 'Unknown'),
                "status": match_data.get('status', ''),
                "match_started": match_data.get('matchStarted', False),
                "match_ended": match_data.get('matchEnded', False),
                "prediction_type": "live_adjusted",
                "team1_win_probability": team1_prob,
                "team2_win_probability": team2_prob,
                "confidence": 0.75,  # Higher confidence for live predictions
                "predicted_winner": team1 if team1_prob > team2_prob else team2,
                "current_score": score,
                "live_factors": {
                    "current_innings": current_innings,
                    "latest_score": score[-1] if score else {},
                    "adjustment_reason": "Live match situation analysis"
                }
            }
            
        except Exception as e:
            logger.error(f"Error in live situation prediction: {str(e)}")
            # Return base prediction on error
            return {
                **base_prediction,
                "prediction_type": "live_fallback",
                "error": "Could not analyze live situation"
            }
    
    def get_match_summary(self, match_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a comprehensive match summary with key statistics
        
        Args:
            match_data: Match data from API
            
        Returns:
            Match summary with statistics and insights
        """
        try:
            teams = match_data.get('teams', [])
            if len(teams) < 2:
                return {"error": "Insufficient team data"}
            
            team1, team2 = teams[0], teams[1]
            score = match_data.get('score', [])
            
            summary = {
                "match_id": match_data.get('id', 'unknown'),
                "teams": {"team1": team1, "team2": team2},
                "venue": match_data.get('venue', 'Unknown'),
                "date": match_data.get('date', 'Unknown'),
                "status": match_data.get('status', ''),
                "match_type": match_data.get('matchType', ''),
                "series": match_data.get('series', ''),
                "match_started": match_data.get('matchStarted', False),
                "match_ended": match_data.get('matchEnded', False)
            }
            
            # Add score information if available
            if score:
                summary["scores"] = []
                for innings in score:
                    innings_info = {
                        "inning": innings.get('inning', ''),
                        "runs": innings.get('r', 0),
                        "wickets": innings.get('w', 0),
                        "overs": innings.get('o', 0)
                    }
                    summary["scores"].append(innings_info)
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating match summary: {str(e)}")
            return {"error": str(e)}