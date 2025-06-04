import unittest
import os
import json
import pandas as pd
import numpy as np
from src.data.processor import DataProcessor

class TestDataProcessor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """Set up test data directory and sample match data"""
        cls.test_data_dir = os.path.join('data', 'cricket_data', 'test')
        os.makedirs(cls.test_data_dir, exist_ok=True)
        
        # Create sample match data for testing
        cls.sample_match = {
            "info": {
                "teams": ["India", "Australia"],
                "dates": ["2024-03-05"],
                "venue": "Sydney Cricket Ground",
                "outcome": {"winner": "India"},
                "toss": {"winner": "Australia", "decision": "bat"}
            },
            "innings": [
                {
                    "team": "Australia",
                    "overs": [
                        {"over": 1, "deliveries": [{"runs": {"total": 4}}, {"runs": {"total": 1}}]},
                        {"over": 2, "deliveries": [{"runs": {"total": 6}}, {"wicket": {}}]}
                    ]
                },
                {
                    "team": "India",
                    "overs": [
                        {"over": 1, "deliveries": [{"runs": {"total": 6}}, {"runs": {"total": 4}}]},
                        {"over": 2, "deliveries": [{"runs": {"total": 2}}, {"runs": {"total": 1}}]}
                    ]
                }
            ]
        }
        
        # Save test match data
        with open(os.path.join(cls.test_data_dir, 'test_match.json'), 'w') as f:
            json.dump(cls.sample_match, f, indent=2)

    def setUp(self):
        """Initialize DataProcessor for each test"""
        self.processor = DataProcessor()
        self.processor.data_dir = self.test_data_dir

    def test_process_all_matches(self):
        """Test match data processing"""
        df = self.processor.process_all_matches()
        
        # Check if DataFrame is created and has expected columns
        self.assertIsNotNone(df)
        self.assertFalse(df.empty)
        self.assertTrue('team1' in df.columns)
        self.assertTrue('team2' in df.columns)
        self.assertTrue('winner' in df.columns)

    def test_calculate_runs(self):
        """Test runs calculation"""
        innings = self.sample_match['innings'][0]
        runs = self.processor._calculate_runs(innings)
        self.assertEqual(runs, 11)  # 4 + 1 + 6 + 0 = 11

    def test_calculate_wickets(self):
        """Test wickets calculation"""
        innings = self.sample_match['innings'][0]
        wickets = self.processor._calculate_wickets(innings)
        self.assertEqual(wickets, 1)

    def test_calculate_dot_balls(self):
        """Test dot balls calculation"""
        innings = self.sample_match['innings'][0]
        dot_balls = self.processor._calculate_dot_balls(innings)
        self.assertEqual(dot_balls, 1)  # One delivery with wicket counts as dot ball

    def test_calculate_boundaries(self):
        """Test boundaries calculation"""
        innings = self.sample_match['innings'][0]
        boundaries = self.processor._calculate_boundaries(innings)
        self.assertEqual(boundaries, 2)  # One 4 and one 6

    def test_valid_team_check(self):
        """Test team validation"""
        self.assertTrue(self.processor._is_valid_team("India"))
        self.assertTrue(self.processor._is_valid_team("Australia"))
        self.assertFalse(self.processor._is_valid_team("InvalidTeam"))

    @classmethod
    def tearDownClass(cls):
        """Clean up test data"""
        import shutil
        if os.path.exists(cls.test_data_dir):
            shutil.rmtree(cls.test_data_dir)

if __name__ == '__main__':
    unittest.main()
