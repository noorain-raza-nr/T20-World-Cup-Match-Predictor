"""
Tournament simulation module for T20 Cricket Prediction platform.
This module handles simulating tournament formats including group stages and knockouts.
"""

import pandas as pd
import numpy as np
import random
from collections import defaultdict
from typing import List, Dict, Tuple, Optional, Any

class TournamentSimulator:
    """
    Class for simulating T20 cricket tournaments including group stages and knockouts.
    """
    
    def __init__(self, predictor, matches_df):
        """
        Initialize the tournament simulator with a match predictor and historical data.
        
        Args:
            predictor: MatchPredictor instance for predicting match outcomes
            matches_df: DataFrame with historical match data
        """
        self.predictor = predictor
        self.matches_df = matches_df
        self.tournament_structure = None
        self.simulation_results = None
        
    def setup_tournament(self, tournament_type="world_cup"):
        """
        Configure the tournament structure.
        
        Args:
            tournament_type: Type of tournament structure to simulate
                             (world_cup, ipl, simple_knockout, etc.)
        
        Returns:
            Dictionary with tournament structure
        """
        if tournament_type == "world_cup":
            # Standard T20 World Cup structure
            self.tournament_structure = {
                "name": "T20 World Cup",
                "groups": {
                    "A": ["India", "Pakistan", "Australia", "England", "South Africa"],
                    "B": ["New Zealand", "West Indies", "Sri Lanka", "Bangladesh", "Afghanistan"]
                },
                "knockout_rounds": ["semi_finals", "final"],
                "teams_per_group_advancing": 2
            }
        elif tournament_type == "ipl":
            # Indian Premier League structure
            self.tournament_structure = {
                "name": "IPL",
                "league_phase": [
                    "Mumbai Indians", "Chennai Super Kings", "Delhi Capitals",
                    "Royal Challengers Bangalore", "Kolkata Knight Riders", 
                    "Rajasthan Royals", "Sunrisers Hyderabad", "Punjab Kings",
                    "Gujarat Titans", "Lucknow Super Giants"
                ],
                "knockout_rounds": ["qualifier_1", "eliminator", "qualifier_2", "final"],
                "teams_advancing": 4
            }
        elif tournament_type == "custom":
            # Empty structure to be filled by the user
            self.tournament_structure = {
                "name": "Custom Tournament",
                "groups": {},
                "knockout_rounds": ["quarter_finals", "semi_finals", "final"],
                "teams_per_group_advancing": 2
            }
        else:
            # Simple knockout tournament
            self.tournament_structure = {
                "name": "Knockout Tournament",
                "teams": ["India", "Pakistan", "Australia", "England", 
                          "New Zealand", "South Africa", "West Indies", "Sri Lanka"],
                "knockout_rounds": ["quarter_finals", "semi_finals", "final"]
            }
        
        return self.tournament_structure
    
    def customize_tournament(self, tournament_data):
        """
        Customize tournament with user-provided structure.
        
        Args:
            tournament_data: Dictionary with tournament configuration
        
        Returns:
            Updated tournament structure
        """
        self.tournament_structure = tournament_data
        return self.tournament_structure
    
    def simulate_group_stage(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Simulate the group stage of a tournament.
        
        Returns:
            Dictionary with group stage results
        """
        if not self.tournament_structure or "groups" not in self.tournament_structure:
            raise ValueError("Tournament structure not configured or does not include groups")
        
        group_results = {}
        
        for group_name, teams in self.tournament_structure["groups"].items():
            group_results[group_name] = []
            
            # Create all possible matches within the group
            for i, team1 in enumerate(teams):
                for team2 in teams[i+1:]:
                    # Predict match outcome
                    prediction = self.predictor.predict_match(team1, team2)
                    
                    # Determine winner based on probability
                    rand_value = random.random()
                    winner = team1 if rand_value < prediction['team1_probability'] else team2
                    
                    # Record match result
                    match_result = {
                        "team1": team1,
                        "team2": team2,
                        "winner": winner,
                        "team1_probability": prediction['team1_probability'],
                        "team2_probability": prediction['team2_probability']
                    }
                    
                    group_results[group_name].append(match_result)
        
        # Calculate team standings
        group_standings = self._calculate_group_standings(group_results)
        
        # Add standings to results
        self.simulation_results = {
            "group_stage": {
                "matches": group_results,
                "standings": group_standings
            }
        }
        
        return self.simulation_results["group_stage"]
    
    def simulate_league_phase(self) -> Dict[str, Any]:
        """
        Simulate a league phase (like IPL) where each team plays against every other team.
        
        Returns:
            Dictionary with league phase results
        """
        if not self.tournament_structure or "league_phase" not in self.tournament_structure:
            raise ValueError("Tournament structure not configured or does not include league phase")
        
        teams = self.tournament_structure["league_phase"]
        matches = []
        
        # Create all possible matches
        for i, team1 in enumerate(teams):
            for team2 in teams[i+1:]:
                # Predict match outcome
                prediction = self.predictor.predict_match(team1, team2)
                
                # Determine winner based on probability
                rand_value = random.random()
                winner = team1 if rand_value < prediction['team1_probability'] else team2
                
                # Record match result
                match_result = {
                    "team1": team1,
                    "team2": team2,
                    "winner": winner,
                    "team1_probability": prediction['team1_probability'],
                    "team2_probability": prediction['team2_probability']
                }
                
                matches.append(match_result)
        
        # Calculate team standings
        standings = self._calculate_league_standings(matches, teams)
        
        # Add standings to results
        self.simulation_results = {
            "league_phase": {
                "matches": matches,
                "standings": standings
            }
        }
        
        return self.simulation_results["league_phase"]
    
    def simulate_knockout_stage(self, qualified_teams=None) -> Dict[str, List[Dict[str, Any]]]:
        """
        Simulate knockout stage (quarter-finals, semi-finals, final).
        
        Args:
            qualified_teams: Optional list of pre-qualified teams for knockout stage
                            If None, uses teams from previous simulation stages
        
        Returns:
            Dictionary with knockout stage results
        """
        if not self.tournament_structure:
            raise ValueError("Tournament structure not configured")
        
        # Determine qualified teams
        if qualified_teams is None:
            if self.simulation_results is None:
                # If no prior simulation, use direct knockout tournament teams
                if "teams" in self.tournament_structure:
                    qualified_teams = self.tournament_structure["teams"]
                else:
                    raise ValueError("No qualified teams provided and no previous simulation results available")
            else:
                # Extract qualified teams from group stage or league phase
                if "group_stage" in self.simulation_results:
                    qualified_teams = self._get_qualified_teams_from_groups()
                elif "league_phase" in self.simulation_results:
                    qualified_teams = self._get_qualified_teams_from_league()
                else:
                    raise ValueError("No qualified teams available from previous simulation stages")
        
        knockout_rounds = self.tournament_structure.get("knockout_rounds", ["semi_finals", "final"])
        knockout_results = {}
        
        current_teams = qualified_teams
        
        for round_name in knockout_rounds:
            round_matches = []
            next_round_teams = []
            
            # Determine number of matches in this round
            num_matches = len(current_teams) // 2
            
            for i in range(num_matches):
                team1 = current_teams[i]
                team2 = current_teams[len(current_teams) - 1 - i]  # Match first with last, etc.
                
                # Predict match outcome
                prediction = self.predictor.predict_match(team1, team2)
                
                # Determine winner based on probability
                rand_value = random.random()
                winner = team1 if rand_value < prediction['team1_probability'] else team2
                
                # Record match result
                match_result = {
                    "team1": team1,
                    "team2": team2,
                    "winner": winner,
                    "team1_probability": prediction['team1_probability'],
                    "team2_probability": prediction['team2_probability']
                }
                
                round_matches.append(match_result)
                next_round_teams.append(winner)
            
            knockout_results[round_name] = round_matches
            current_teams = next_round_teams
        
        # Add knockout stage to results
        if self.simulation_results is None:
            self.simulation_results = {}
        
        self.simulation_results["knockout_stage"] = knockout_results
        
        return knockout_results
    
    def get_tournament_winner(self) -> Optional[str]:
        """
        Get the tournament winner after simulation.
        
        Returns:
            Name of the tournament winner
        """
        if not self.simulation_results or "knockout_stage" not in self.simulation_results:
            return None
        
        knockout_results = self.simulation_results["knockout_stage"]
        
        # Get knockout rounds from structure or use a fallback approach
        knockout_rounds = self.tournament_structure.get("knockout_rounds", [])
        
        # If knockout_rounds is empty or not available, try to find the last round from results
        if not knockout_rounds and knockout_results:
            # Find the last round (final) based on the number of matches
            rounds_by_match_count = sorted(knockout_results.keys(), 
                                          key=lambda r: len(knockout_results[r]))
            final_round = rounds_by_match_count[0]  # Round with the fewest matches is the final
        else:
            # Use the last knockout round from the structure
            final_round = knockout_rounds[-1] if knockout_rounds else None
        
        if final_round and final_round in knockout_results and knockout_results[final_round]:
            return knockout_results[final_round][0]["winner"]
        
        return None
    
    def get_complete_simulation_results(self) -> Dict[str, Any]:
        """
        Get complete tournament simulation results.
        
        Returns:
            Dictionary with all simulation results
        """
        return self.simulation_results
    
    def _calculate_group_standings(self, group_results) -> Dict[str, List[Dict[str, Any]]]:
        """
        Calculate team standings from group match results.
        
        Args:
            group_results: Dictionary with group match results
            
        Returns:
            Dictionary with team standings per group
        """
        group_standings = {}
        
        for group_name, matches in group_results.items():
            # Initialize team stats
            team_stats = {}
            teams = self.tournament_structure["groups"][group_name]
            
            for team in teams:
                team_stats[team] = {
                    "team": team,
                    "matches_played": 0,
                    "wins": 0,
                    "losses": 0,
                    "points": 0,
                    "net_run_rate": round(random.uniform(-2.0, 2.0), 2)  # Simulated NRR
                }
            
            # Update stats based on match results
            for match in matches:
                team1 = match["team1"]
                team2 = match["team2"]
                winner = match["winner"]
                
                team_stats[team1]["matches_played"] += 1
                team_stats[team2]["matches_played"] += 1
                
                if winner == team1:
                    team_stats[team1]["wins"] += 1
                    team_stats[team1]["points"] += 2
                    team_stats[team2]["losses"] += 1
                else:
                    team_stats[team2]["wins"] += 1
                    team_stats[team2]["points"] += 2
                    team_stats[team1]["losses"] += 1
            
            # Sort teams by points, then by NRR
            sorted_teams = sorted(
                team_stats.values(),
                key=lambda x: (x["points"], x["net_run_rate"]),
                reverse=True
            )
            
            group_standings[group_name] = sorted_teams
        
        return group_standings
    
    def _calculate_league_standings(self, matches, teams) -> List[Dict[str, Any]]:
        """
        Calculate team standings from league match results.
        
        Args:
            matches: List of match results
            teams: List of teams in the league
            
        Returns:
            List with team standings
        """
        # Initialize team stats
        team_stats = {}
        
        for team in teams:
            team_stats[team] = {
                "team": team,
                "matches_played": 0,
                "wins": 0,
                "losses": 0,
                "points": 0,
                "net_run_rate": round(random.uniform(-2.0, 2.0), 2)  # Simulated NRR
            }
        
        # Update stats based on match results
        for match in matches:
            team1 = match["team1"]
            team2 = match["team2"]
            winner = match["winner"]
            
            team_stats[team1]["matches_played"] += 1
            team_stats[team2]["matches_played"] += 1
            
            if winner == team1:
                team_stats[team1]["wins"] += 1
                team_stats[team1]["points"] += 2
                team_stats[team2]["losses"] += 1
            else:
                team_stats[team2]["wins"] += 1
                team_stats[team2]["points"] += 2
                team_stats[team1]["losses"] += 1
        
        # Sort teams by points, then by NRR
        sorted_teams = sorted(
            team_stats.values(),
            key=lambda x: (x["points"], x["net_run_rate"]),
            reverse=True
        )
        
        return sorted_teams
    
    def _get_qualified_teams_from_groups(self) -> List[str]:
        """
        Get qualified teams from group stage standings.
        
        Returns:
            List of qualified teams
        """
        if not self.simulation_results or "group_stage" not in self.simulation_results:
            raise ValueError("Group stage not simulated yet")
        
        group_standings = self.simulation_results["group_stage"]["standings"]
        teams_per_group = self.tournament_structure.get("teams_per_group_advancing", 2)
        qualified_teams = []
        
        for group_name, standings in group_standings.items():
            for i in range(min(teams_per_group, len(standings))):
                qualified_teams.append(standings[i]["team"])
        
        return qualified_teams
    
    def _get_qualified_teams_from_league(self) -> List[str]:
        """
        Get qualified teams from league phase standings.
        
        Returns:
            List of qualified teams
        """
        if not self.simulation_results or "league_phase" not in self.simulation_results:
            raise ValueError("League phase not simulated yet")
        
        standings = self.simulation_results["league_phase"]["standings"]
        teams_advancing = self.tournament_structure.get("teams_advancing", 4)
        
        qualified_teams = [team["team"] for team in standings[:teams_advancing]]
        
        return qualified_teams
    
    def get_team_stats(self, team_name: str) -> Dict[str, Any]:
        """
        Get detailed team statistics from tournament simulation results
        
        Args:
            team_name: Name of the team to get statistics for
            
        Returns:
            Dictionary with team statistics
        """
        if not self.simulation_results:
            return {}
        
        # Initialize stats dictionary
        team_stats = {
            "matches_played": 0,
            "matches_won": 0,
            "matches_lost": 0,
            "win_rate": 0.0,
            "avg_score": 0.0,
            "batting_strength": 0.7,  # Default values
            "bowling_strength": 0.7,
            "fielding_strength": 0.7,
            "current_form": 0.7,
            "experience": 0.7,
            "reached_stage": "Unknown"
        }
        
        # Find team matches in group stage
        if "group_stage" in self.simulation_results:
            group_matches = []
            for group, matches in self.simulation_results["group_stage"]["matches"].items():
                for match in matches:
                    if match["team1"] == team_name or match["team2"] == team_name:
                        group_matches.append(match)
            
            # Calculate group stage statistics
            if group_matches:
                team_stats["matches_played"] += len(group_matches)
                team_stats["matches_won"] += sum(1 for m in group_matches if m["winner"] == team_name)
                team_stats["matches_lost"] += sum(1 for m in group_matches if m["winner"] != team_name)
                
                # Get average score
                team_scores = []
                for match in group_matches:
                    if match["team1"] == team_name and "team1_score" in match:
                        team_scores.append(match["team1_score"])
                    elif match["team2"] == team_name and "team2_score" in match:
                        team_scores.append(match["team2_score"])
                
                if team_scores:
                    team_stats["avg_score"] = sum(team_scores) / len(team_scores)
            
            # Determine if team advanced from group stage
            if "standings" in self.simulation_results["group_stage"]:
                for group, standings in self.simulation_results["group_stage"]["standings"].items():
                    for i, team_data in enumerate(standings):
                        if team_data["team"] == team_name:
                            # Assuming top 2 teams qualify
                            if i < 2:
                                team_stats["reached_stage"] = "Knockout Stage"
                            else:
                                team_stats["reached_stage"] = "Group Stage"
        
        # Find team matches in league phase
        elif "league_phase" in self.simulation_results:
            league_matches = []
            for match in self.simulation_results["league_phase"]["matches"]:
                if match["team1"] == team_name or match["team2"] == team_name:
                    league_matches.append(match)
            
            # Calculate league statistics
            if league_matches:
                team_stats["matches_played"] += len(league_matches)
                team_stats["matches_won"] += sum(1 for m in league_matches if m["winner"] == team_name)
                team_stats["matches_lost"] += sum(1 for m in league_matches if m["winner"] != team_name)
                
                # Get average score
                team_scores = []
                for match in league_matches:
                    if match["team1"] == team_name and "team1_score" in match:
                        team_scores.append(match["team1_score"])
                    elif match["team2"] == team_name and "team2_score" in match:
                        team_scores.append(match["team2_score"])
                
                if team_scores:
                    team_stats["avg_score"] = sum(team_scores) / len(team_scores)
            
            # Determine if team advanced from league phase
            if "standings" in self.simulation_results["league_phase"]:
                for i, team_data in enumerate(self.simulation_results["league_phase"]["standings"]):
                    if team_data["team"] == team_name:
                        # Assuming top 4 teams qualify for playoffs
                        if i < 4:
                            team_stats["reached_stage"] = "Playoff"
                        else:
                            team_stats["reached_stage"] = "League"
        
        # Find team matches in knockout stage
        if "knockout_results" in self.simulation_results:
            knockout_matches = []
            for round_name, matches in self.simulation_results["knockout_results"].items():
                for match in matches:
                    if match["team1"] == team_name or match["team2"] == team_name:
                        knockout_matches.append((round_name, match))
            
            # Calculate knockout statistics
            if knockout_matches:
                team_stats["matches_played"] += len(knockout_matches)
                team_stats["matches_won"] += sum(1 for r, m in knockout_matches if m["winner"] == team_name)
                team_stats["matches_lost"] += sum(1 for r, m in knockout_matches if m["winner"] != team_name)
                
                # Determine furthest stage reached
                if any(r == "final" for r, m in knockout_matches):
                    team_stats["reached_stage"] = "Final"
                    # Check if they won the final
                    finals = [m for r, m in knockout_matches if r == "final"]
                    if any(m["winner"] == team_name for m in finals):
                        team_stats["reached_stage"] = "Winner"
                elif any(r in ["semi_finals", "qualifier_2"] for r, m in knockout_matches):
                    team_stats["reached_stage"] = "Semi Finals"
                elif any(r in ["quarterfinals", "eliminator", "qualifier_1"] for r, m in knockout_matches):
                    team_stats["reached_stage"] = "Quarter Finals"
        
        # Calculate win rate
        if team_stats["matches_played"] > 0:
            team_stats["win_rate"] = team_stats["matches_won"] / team_stats["matches_played"]
        
        # Generate strength ratings based on performance
        team_stats["batting_strength"] = min(1.0, 0.5 + (team_stats["avg_score"] / 200) + (team_stats["win_rate"] * 0.2))
        team_stats["bowling_strength"] = min(1.0, 0.5 + (team_stats["win_rate"] * 0.4))
        team_stats["current_form"] = min(1.0, team_stats["win_rate"] * 1.2)
        
        # Random variation to make each team unique
        import random
        random.seed(hash(team_name))
        team_stats["fielding_strength"] = min(1.0, 0.5 + random.uniform(0, 0.5))
        team_stats["experience"] = min(1.0, 0.6 + random.uniform(0, 0.4))
        
        return team_stats