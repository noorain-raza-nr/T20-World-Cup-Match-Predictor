import os
import pickle
import pandas as pd
import logging
from datetime import datetime, timedelta
import hashlib

# Configure logging
logger = logging.getLogger(__name__)

class DataCacheManager:
    """
    Centralized cache manager for all data processing and model training
    to minimize redundant operations and improve startup performance.
    """
    
    def __init__(self):
        self.cache_dir = 'data/cricket_data/cache'
        self.models_dir = 'data/cricket_data/models'
        self.processed_dir = 'data/cricket_data/processed'
        
        # Create cache directories
        for directory in [self.cache_dir, self.models_dir, self.processed_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Cache file paths
        self.matches_cache = os.path.join(self.processed_dir, 'matches.csv')
        self.players_cache = os.path.join(self.processed_dir, 'player_performances.csv')
        self.predictor_cache = os.path.join(self.cache_dir, 'trained_predictor.pkl')
        self.cache_metadata = os.path.join(self.cache_dir, 'cache_metadata.pkl')
        
    def is_cache_valid(self, cache_path, max_age_hours=24):
        """Check if cache file exists and is within the specified age limit"""
        if not os.path.exists(cache_path):
            return False
            
        try:
            file_age = (datetime.now().timestamp() - os.path.getmtime(cache_path)) / 3600
            return file_age < max_age_hours
        except Exception:
            return False
    
    def get_cached_matches(self):
        """Get cached match data if available and valid"""
        if self.is_cache_valid(self.matches_cache, max_age_hours=24):
            try:
                df = pd.read_csv(self.matches_cache)
                if not df.empty and len(df) > 1000:
                    file_age = (datetime.now().timestamp() - os.path.getmtime(self.matches_cache)) / 3600
                    logger.info(f"Using cached match data ({len(df)} matches, {file_age:.1f} hours old)")
                    return df
            except Exception as e:
                logger.warning(f"Error reading cached match data: {e}")
        
        return None
    
    def get_cached_players(self):
        """Get cached player data if available and valid"""
        if self.is_cache_valid(self.players_cache, max_age_hours=24):
            try:
                df = pd.read_csv(self.players_cache)
                if not df.empty and len(df) > 500:
                    file_age = (datetime.now().timestamp() - os.path.getmtime(self.players_cache)) / 3600
                    logger.info(f"Using cached player data ({len(df)} players, {file_age:.1f} hours old)")
                    return df
            except Exception as e:
                logger.warning(f"Error reading cached player data: {e}")
        
        return None
    
    def get_cached_predictor(self):
        """Get cached trained predictor if available and valid"""
        if self.is_cache_valid(self.predictor_cache, max_age_hours=168):  # 7 days
            try:
                with open(self.predictor_cache, 'rb') as f:
                    predictor = pickle.load(f)
                
                file_age = (datetime.now().timestamp() - os.path.getmtime(self.predictor_cache)) / (24 * 3600)
                logger.info(f"Using cached trained predictor ({file_age:.1f} days old)")
                return predictor
            except Exception as e:
                logger.warning(f"Error reading cached predictor: {e}")
        
        return None
    
    def save_cached_predictor(self, predictor):
        """Save trained predictor to cache"""
        try:
            with open(self.predictor_cache, 'wb') as f:
                pickle.dump(predictor, f)
            logger.info("Trained predictor saved to cache")
        except Exception as e:
            logger.warning(f"Error saving predictor to cache: {e}")
    
    def get_data_hash(self, matches_df):
        """Generate a hash of the match data to detect changes"""
        try:
            # Create a simple hash based on data shape and recent matches
            data_signature = f"{len(matches_df)}_{matches_df.iloc[0]['date'] if not matches_df.empty else 'empty'}"
            return hashlib.md5(data_signature.encode()).hexdigest()
        except Exception:
            return "unknown"
    
    def clear_cache(self):
        """Clear all cached data (for debugging or forced refresh)"""
        cache_files = [
            self.matches_cache,
            self.players_cache, 
            self.predictor_cache,
            self.cache_metadata
        ]
        
        for cache_file in cache_files:
            try:
                if os.path.exists(cache_file):
                    os.remove(cache_file)
                    logger.info(f"Cleared cache file: {cache_file}")
            except Exception as e:
                logger.warning(f"Error clearing cache file {cache_file}: {e}")
    
    def get_cache_stats(self):
        """Get statistics about cached data"""
        stats = {
            'matches_cached': os.path.exists(self.matches_cache),
            'players_cached': os.path.exists(self.players_cache),
            'predictor_cached': os.path.exists(self.predictor_cache),
        }
        
        for cache_name, cache_exists in stats.items():
            if cache_exists:
                cache_path = getattr(self, cache_name.replace('_cached', '_cache'))
                try:
                    file_age = (datetime.now().timestamp() - os.path.getmtime(cache_path)) / 3600
                    stats[f'{cache_name}_age_hours'] = file_age
                except Exception:
                    stats[f'{cache_name}_age_hours'] = None
        
        return stats