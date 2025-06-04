"""
Live Cricket Commentary System
Fetches and processes real-time ball-by-ball commentary from cricket APIs
"""

import requests
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)

class LiveCommentarySystem:
    """
    System for fetching and processing live cricket commentary and ball-by-ball data
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize live commentary system
        
        Args:
            api_key: Cricket API key for fetching live data (optional, uses .env if not provided)
        """
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        self.api_key = api_key or os.getenv('CRICKET_API_KEY')
        self.base_url = "https://api.cricapi.com/v1"
        
    def get_live_commentary(self, match_id: str) -> Dict[str, Any]:
        """
        Fetch live commentary for a specific match
        
        Args:
            match_id: Unique identifier for the match
            
        Returns:
            Dictionary containing commentary data
        """
        try:
            url = f"{self.base_url}/match_scorecard?apikey={self.api_key}&id={match_id}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return self._process_commentary_data(data.get('data', {}))
                else:
                    logger.error(f"API returned error: {data.get('status')}")
                    return {"error": "API error"}
            else:
                logger.error(f"API request failed with status code: {response.status_code}")
                return {"error": "API request failed"}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching commentary: {str(e)}")
            return {"error": str(e)}
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return {"error": str(e)}
    
    def _process_commentary_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process raw commentary data into structured format
        
        Args:
            data: Raw commentary data from API
            
        Returns:
            Processed commentary data
        """
        processed_data = {
            "match_info": self._extract_match_info(data),
            "scorecard": self._extract_scorecard(data),
            "commentary": self._extract_ball_by_ball(data),
            "partnerships": self._extract_partnerships(data),
            "fall_of_wickets": self._extract_fall_of_wickets(data),
            "bowling_figures": self._extract_bowling_figures(data)
        }
        
        return processed_data
    
    def _extract_match_info(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract basic match information"""
        return {
            "match_id": data.get("id", ""),
            "teams": data.get("teams", []),
            "venue": data.get("venue", ""),
            "status": data.get("status", ""),
            "match_type": data.get("matchType", ""),
            "series": data.get("series", ""),
            "date": data.get("date", ""),
            "toss": data.get("toss", {}),
            "current_innings": len(data.get("score", []))
        }
    
    def _extract_scorecard(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract detailed scorecard information"""
        scorecard = []
        scores = data.get("score", [])
        
        for score in scores:
            innings_data = {
                "inning": score.get("inning", ""),
                "runs": score.get("r", 0),
                "wickets": score.get("w", 0),
                "overs": score.get("o", 0),
                "run_rate": score.get("r", 0) / max(score.get("o", 0.1), 0.1),
                "extras": score.get("extras", 0),
                "projected_score": self._calculate_projected_score(score)
            }
            scorecard.append(innings_data)
        
        return scorecard
    
    def _calculate_projected_score(self, score: Dict[str, Any]) -> float:
        """Calculate projected final score based on current run rate"""
        runs = score.get("r", 0)
        overs = score.get("o", 0)
        
        if overs == 0:
            return 0
        
        run_rate = runs / overs
        remaining_overs = 20 - overs
        
        if remaining_overs <= 0:
            return runs
        
        return runs + (run_rate * remaining_overs)
    
    def _extract_ball_by_ball(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract ball-by-ball commentary"""
        commentary = []
        
        # Extract from commentary field if available
        if "commentary" in data:
            for ball in data["commentary"]:
                ball_data = {
                    "over": ball.get("over", ""),
                    "ball": ball.get("ball", ""),
                    "batsman": ball.get("batsman", ""),
                    "bowler": ball.get("bowler", ""),
                    "runs": ball.get("runs", 0),
                    "commentary_text": ball.get("commentary", ""),
                    "timestamp": ball.get("timestamp", ""),
                    "wicket": ball.get("wicket", False),
                    "boundary": ball.get("boundary", False)
                }
                commentary.append(ball_data)
        
        return commentary
    
    def _extract_partnerships(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract current and recent partnerships"""
        partnerships = []
        
        # Extract partnership information if available
        if "partnerships" in data:
            for partnership in data["partnerships"]:
                partnership_data = {
                    "batsman1": partnership.get("batsman1", ""),
                    "batsman2": partnership.get("batsman2", ""),
                    "runs": partnership.get("runs", 0),
                    "balls": partnership.get("balls", 0),
                    "run_rate": partnership.get("runs", 0) / max(partnership.get("balls", 1), 1) * 6,
                    "active": partnership.get("active", False)
                }
                partnerships.append(partnership_data)
        
        return partnerships
    
    def _extract_fall_of_wickets(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract fall of wickets information"""
        fall_of_wickets = []
        
        if "fall_of_wickets" in data:
            for wicket in data["fall_of_wickets"]:
                wicket_data = {
                    "wicket_number": wicket.get("wicket", 0),
                    "runs": wicket.get("runs", 0),
                    "overs": wicket.get("overs", 0),
                    "batsman": wicket.get("batsman", ""),
                    "bowler": wicket.get("bowler", ""),
                    "dismissal_type": wicket.get("dismissal", "")
                }
                fall_of_wickets.append(wicket_data)
        
        return fall_of_wickets
    
    def _extract_bowling_figures(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract bowling figures for current innings"""
        bowling_figures = []
        
        if "bowling" in data:
            for bowler in data["bowling"]:
                bowler_data = {
                    "name": bowler.get("name", ""),
                    "overs": bowler.get("overs", 0),
                    "maidens": bowler.get("maidens", 0),
                    "runs": bowler.get("runs", 0),
                    "wickets": bowler.get("wickets", 0),
                    "economy": bowler.get("runs", 0) / max(bowler.get("overs", 0.1), 0.1),
                    "wides": bowler.get("wides", 0),
                    "noballs": bowler.get("noballs", 0)
                }
                bowling_figures.append(bowler_data)
        
        return bowling_figures
    
    def get_match_momentum(self, commentary_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate match momentum based on recent balls
        
        Args:
            commentary_data: Processed commentary data
            
        Returns:
            Momentum analysis
        """
        commentary = commentary_data.get("commentary", [])
        recent_balls = commentary[-12:] if len(commentary) >= 12 else commentary  # Last 2 overs
        
        if not recent_balls:
            return {"momentum": "neutral", "description": "No recent data available"}
        
        total_runs = sum(ball.get("runs", 0) for ball in recent_balls)
        boundaries = sum(1 for ball in recent_balls if ball.get("boundary", False))
        wickets = sum(1 for ball in recent_balls if ball.get("wicket", False))
        
        run_rate = total_runs / max(len(recent_balls), 1) * 6
        
        if wickets >= 2:
            return {
                "momentum": "bowling_dominant",
                "description": "Bowling team on top with recent wickets",
                "indicator": "🎯"
            }
        elif run_rate >= 12:
            return {
                "momentum": "batting_explosive",
                "description": "Explosive batting performance",
                "indicator": "🚀"
            }
        elif run_rate >= 8:
            return {
                "momentum": "batting_good",
                "description": "Good batting momentum",
                "indicator": "📈"
            }
        elif run_rate <= 4:
            return {
                "momentum": "tight_bowling",
                "description": "Tight bowling restricting runs",
                "indicator": "🔒"
            }
        else:
            return {
                "momentum": "balanced",
                "description": "Evenly contested phase",
                "indicator": "⚖️"
            }
    
    def get_key_moments(self, commentary_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Extract key moments from the match
        
        Args:
            commentary_data: Processed commentary data
            
        Returns:
            List of key moments
        """
        key_moments = []
        commentary = commentary_data.get("commentary", [])
        
        for ball in commentary:
            # Identify key moments
            if ball.get("wicket", False):
                key_moments.append({
                    "type": "wicket",
                    "description": f"Wicket! {ball.get('batsman', 'Batsman')} dismissed by {ball.get('bowler', 'Bowler')}",
                    "over": ball.get("over", ""),
                    "importance": "high"
                })
            elif ball.get("runs", 0) >= 6:
                key_moments.append({
                    "type": "six",
                    "description": f"SIX! {ball.get('batsman', 'Batsman')} hits a maximum",
                    "over": ball.get("over", ""),
                    "importance": "medium"
                })
            elif ball.get("runs", 0) == 4:
                key_moments.append({
                    "type": "four",
                    "description": f"FOUR! Boundary by {ball.get('batsman', 'Batsman')}",
                    "over": ball.get("over", ""),
                    "importance": "low"
                })
        
        # Sort by importance and return most recent key moments
        key_moments.sort(key=lambda x: {"high": 3, "medium": 2, "low": 1}[x["importance"]], reverse=True)
        return key_moments[:10]  # Return top 10 key moments

class MatchStatistics:
    """
    Calculate advanced match statistics from live data
    """
    
    @staticmethod
    def calculate_required_run_rate(target: int, current_score: int, overs_remaining: float) -> float:
        """Calculate required run rate for chasing team"""
        runs_needed = target - current_score
        return runs_needed / max(overs_remaining, 0.1) if overs_remaining > 0 else 0
    
    @staticmethod
    def calculate_win_probability_adjustment(commentary_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate win probability adjustments based on current match situation
        
        Args:
            commentary_data: Processed commentary data
            
        Returns:
            Win probability adjustments
        """
        scorecard = commentary_data.get("scorecard", [])
        if len(scorecard) < 2:
            return {"adjustment": 0, "reason": "First innings in progress"}
        
        first_innings = scorecard[0]
        second_innings = scorecard[1]
        
        target = first_innings["runs"] + 1
        current_score = second_innings["runs"]
        current_overs = second_innings["overs"]
        wickets_lost = second_innings["wickets"]
        
        overs_remaining = 20 - current_overs
        runs_needed = target - current_score
        
        if overs_remaining <= 0:
            if current_score >= target:
                return {"adjustment": 1.0, "reason": "Target achieved"}
            else:
                return {"adjustment": -1.0, "reason": "Target not achieved"}
        
        required_run_rate = runs_needed / overs_remaining
        current_run_rate = current_score / current_overs if current_overs > 0 else 0
        
        # Calculate probability adjustment based on various factors
        wickets_factor = (10 - wickets_lost) / 10
        run_rate_factor = min(current_run_rate / max(required_run_rate, 0.1), 2.0)
        
        # Combine factors
        overall_factor = (wickets_factor + run_rate_factor) / 2
        
        # Convert to probability adjustment (-0.5 to +0.5)
        adjustment = (overall_factor - 1.0) * 0.5
        
        return {
            "adjustment": max(-0.5, min(0.5, adjustment)),
            "required_run_rate": required_run_rate,
            "current_run_rate": current_run_rate,
            "wickets_remaining": 10 - wickets_lost,
            "runs_needed": runs_needed,
            "overs_remaining": overs_remaining
        }