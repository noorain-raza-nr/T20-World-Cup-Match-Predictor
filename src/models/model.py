import logging
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import xgboost as xgb
import numpy as np
import pandas as pd
import pickle
import os
from datetime import datetime

# ********************************************************************
# EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
# ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
# UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
# ********************************************************************

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CricketPredictor:
    def __init__(self):
        self.model = None
        self.feature_importance = None
        self.preprocessor = None
        self.model_cache_dir = 'data/cricket_data/models'
        self.model_path = os.path.join(self.model_cache_dir, 'cricket_predictor.pkl')
        self.preprocessor_path = os.path.join(self.model_cache_dir, 'preprocessor.pkl')
        os.makedirs(self.model_cache_dir, exist_ok=True)
        self._load_or_prepare_model()

    def _load_or_prepare_model(self):
        """Load cached model or prepare new one if cache doesn't exist"""
        try:
            # Try to load cached model and preprocessor
            if self._load_cached_model():
                logger.info("Successfully loaded cached model and preprocessor")
                return
            
            # If no cached model, prepare new one
            logger.info("No cached model found, preparing new model...")
            self._prepare_model()
            
        except Exception as e:
            logger.error(f"Error in model loading/preparation: {str(e)}")
            # Fallback to preparing new model
            self._prepare_model()

    def _load_cached_model(self):
        """Load cached model and preprocessor if they exist and are recent"""
        try:
            if os.path.exists(self.model_path) and os.path.exists(self.preprocessor_path):
                # Check if cached model is recent (less than 7 days old)
                model_age = (datetime.now().timestamp() - os.path.getmtime(self.model_path)) / (24 * 3600)
                
                if model_age < 7:  # Use cached model if less than 7 days old
                    with open(self.model_path, 'rb') as f:
                        self.model = pickle.load(f)
                    
                    with open(self.preprocessor_path, 'rb') as f:
                        self.preprocessor = pickle.load(f)
                    
                    logger.info(f"Loaded cached model ({model_age:.1f} days old)")
                    return True
                else:
                    logger.info(f"Cached model is {model_age:.1f} days old, creating new model")
                    
            return False
            
        except Exception as e:
            logger.warning(f"Error loading cached model: {e}")
            return False

    def _save_model(self):
        """Save trained model and preprocessor to cache"""
        try:
            with open(self.model_path, 'wb') as f:
                pickle.dump(self.model, f)
            
            with open(self.preprocessor_path, 'wb') as f:
                pickle.dump(self.preprocessor, f)
            
            logger.info("Model and preprocessor saved to cache")
            
        except Exception as e:
            logger.warning(f"Error saving model to cache: {e}")

    def _prepare_model(self):
        """Initialize and configure the prediction model"""
        try:
            # Create preprocessing pipeline
            self.preprocessor = Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ])

            # Define base models
            models = {
                'xgb': xgb.XGBClassifier(
                    n_estimators=200,
                    learning_rate=0.1,
                    max_depth=6,
                    min_child_weight=3,
                    gamma=0.1,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    objective='binary:logistic',
                    random_state=42
                ),
                'rf': RandomForestClassifier(
                    n_estimators=200,
                    max_depth=10,
                    min_samples_split=5,
                    random_state=42
                ),
                'gb': GradientBoostingClassifier(
                    n_estimators=200,
                    learning_rate=0.1,
                    max_depth=5,
                    random_state=42
                )
            }

            # Create voting ensemble
            self.model = VotingClassifier(
                estimators=[
                    ('xgb', models['xgb']),
                    ('rf', models['rf']),
                    ('gb', models['gb'])
                ],
                voting='soft'
            )

            logger.info("Model preparation completed successfully")

        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise

    def train(self, X, y):
        """Train the model with enhanced features"""
        try:
            logger.info("Starting model training...")
            logger.info(f"Training data shape: X={X.shape}, y={y.shape}")

            # Preprocess features
            X_processed = self.preprocessor.fit_transform(X)

            # Train the ensemble model
            self.model.fit(X_processed, y)

            # Calculate feature importance (using RandomForest component)
            rf_model = self.model.named_estimators_['rf']
            self.feature_importance = pd.Series(
                rf_model.feature_importances_,
                index=X.columns
            ).sort_values(ascending=False)

            logger.info("Model training completed successfully")

            # Save the trained model to cache
            self._save_model()

            # Calculate and log training metrics
            self._log_training_metrics(X_processed, y)

        except Exception as e:
            logger.error(f"Error during model training: {str(e)}")
            raise

    def predict_match(self, features):
        """Make match prediction with confidence scores"""
        try:
            # Preprocess features
            X_processed = self.preprocessor.transform(features)

            # Get probability predictions from each model
            probabilities = self.model.predict_proba(X_processed)[0]

            # Calculate prediction confidence
            confidence = np.max(probabilities)
            prediction_margin = abs(probabilities[1] - probabilities[0])
            confidence_score = (confidence + prediction_margin) / 2

            prediction = {
                'team1_probability': probabilities[1],
                'team2_probability': probabilities[0],
                'confidence_score': confidence_score,
                'feature_importance': self.feature_importance.to_dict() if self.feature_importance is not None else None
            }

            logger.info(f"Prediction generated: {prediction}")
            return prediction

        except Exception as e:
            logger.error(f"Error during prediction: {str(e)}")
            raise

    def _log_training_metrics(self, X, y):
        """Log detailed training metrics"""
        try:
            # Adjust number of cross-validation splits based on sample size
            n_splits = min(3, min(np.bincount(y)))  # Use minimum of 3 or smallest class size

            # ********************************************************************
            # EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
            # ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
            # UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
            # ********************************************************************

            if n_splits > 1:
                # Calculate cross-validation scores only if we have enough samples
                cv_scores = cross_val_score(self.model, X, y, cv=n_splits)
                logger.info("Training Metrics:")
                logger.info(f"Cross-validation scores: {cv_scores}")
                logger.info(f"Mean CV score: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
            else:
                logger.warning("Insufficient samples for cross-validation")

            # Log feature importance summary
            if self.feature_importance is not None:
                logger.info("\nTop 5 Most Important Features:")
                for feature, importance in self.feature_importance.head().items():
                    logger.info(f"{feature}: {importance:.4f}")

        except Exception as e:
            logger.error(f"Error calculating training metrics: {str(e)}")

    def get_feature_importance(self):
        """Return feature importance ranking"""
        if self.feature_importance is not None:
            return self.feature_importance.to_dict()
        return None

# ********************************************************************
# EXCLUSIVE INTELLECTUAL PROPERTY - Designed, Engineered and Developed by Noorain Raza
# ALL RIGHTS RESERVED AND STRICTLY PROTECTED UNDER COPYRIGHT LAW TILL 2030
# UNAUTHORIZED REPRODUCTION, DISTRIBUTION OR MODIFICATION STRICTLY PROHIBITED
# ********************************************************************