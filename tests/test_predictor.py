import unittest
import pandas as pd
import numpy as np
from src.models.predictor import MatchPredictor
from src.models.model import CricketPredictor

class TestMatchPredictor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Set up test data"""
        # Create sample match data for testing with diverse outcomes
        cls.test_matches = pd.DataFrame({
            'team1_original': ['India', 'Australia', 'England', 'Pakistan', 'South Africa'],
            'team2_original': ['Australia', 'England', 'India', 'India', 'Australia'],
            'winner_original': ['India', 'Australia', 'England', 'India', 'Australia'],
            'date': pd.date_range(start='2024-01-01', periods=5),
            'venue_original': ['SCG', 'MCG', 'Lords', 'Eden Gardens', 'Wanderers'],
            'team1_runs': [180, 190, 170, 200, 185],
            'team2_runs': [160, 180, 165, 180, 190],
            'team1_wickets': [4, 5, 6, 3, 7],
            'team2_wickets': [10, 8, 7, 9, 6],
            'team1_boundaries': [15, 16, 14, 18, 15],
            'team2_boundaries': [12, 14, 13, 15, 16],
            'team1_dot_balls': [30, 28, 32, 25, 30],
            'team2_dot_balls': [35, 33, 34, 32, 28]
        })

    def setUp(self):
        """Initialize predictor for each test"""
        self.predictor = MatchPredictor(self.test_matches)

    def test_predict_match(self):
        """Test basic match prediction"""
        prediction = self.predictor.predict_match('India', 'Australia')

        self.assertIsNotNone(prediction)
        self.assertTrue('team1_probability' in prediction)
        self.assertTrue('team2_probability' in prediction)
        self.assertTrue('confidence_score' in prediction)

    def test_predict_live_match(self):
        """Test live match prediction"""
        match_situation = {
            'batting_team': 'India',
            'bowling_team': 'Australia',
            'current_over': 10.0,
            'runs_scored': 90,
            'wickets_lost': 2,
            'run_rate': 9.0,
            'target': 180,
            'required_rate': 9.0,
            'pitch_condition': 'Batting Friendly',
            'weather': 'Clear',
            'dew_factor': 5,
            'venue': 'SCG',
            'pressure_situation': 'Normal'
        }

        prediction = self.predictor.predict_live_match(match_situation)

        self.assertIsNotNone(prediction)
        self.assertTrue('win_probability' in prediction)
        self.assertTrue('projected_score' in prediction)
        self.assertTrue('confidence' in prediction)
        self.assertTrue('key_factors' in prediction)

    def test_get_recent_form(self):
        """Test recent form calculation"""
        form = self.predictor.get_recent_form('India', 'Australia')

        self.assertIsNotNone(form)
        self.assertTrue('India' in form)
        self.assertTrue('Australia' in form)
        self.assertTrue(isinstance(form['India'], list))
        self.assertTrue(isinstance(form['Australia'], list))

    def test_get_head_to_head_analysis(self):
        """Test head-to-head analysis"""
        analysis = self.predictor.get_head_to_head_analysis('India', 'Australia')

        self.assertIsNotNone(analysis)
        self.assertTrue('total_matches' in analysis)
        self.assertTrue('head_to_head_stats' in analysis)
        self.assertTrue('recent_encounters' in analysis)

    def test_get_team_stats(self):
        """Test team statistics calculation"""
        stats = self.predictor._get_team_stats('India')

        self.assertIsNotNone(stats)
        self.assertTrue('win_rate' in stats)
        self.assertTrue('momentum' in stats)
        self.assertTrue('avg_runs' in stats)
        self.assertTrue('avg_wickets' in stats)
        self.assertTrue('boundary_rate' in stats)
        self.assertTrue('dot_ball_rate' in stats)

if __name__ == '__main__':
    unittest.main()