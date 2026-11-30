"""
Football Match Prediction Model
This module contains a machine learning model that predicts football match outcomes
(Win, Loss, or Draw) based on various team and player performance metrics.
"""

# Import necessary libraries for data processing, modeling, and visualization
import pandas as pd  # Data manipulation and analysis
import numpy as np  # Numerical computing
from sklearn.model_selection import train_test_split  # Splitting data into training and testing sets
from sklearn.preprocessing import StandardScaler, LabelEncoder  # Data normalization and encoding
from sklearn.ensemble import RandomForestClassifier  # Random Forest algorithm for classification
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score  # Evaluation metrics
import joblib  # Saving and loading trained models
import warnings  # Suppress warnings for cleaner output
from typing import Dict, List, Union, overload  # Type hints for better code clarity
warnings.filterwarnings('ignore')


class FootballPredictionModel:
    """
    A class to build and manage a football match prediction model.
    
    This model uses historical match data to predict outcomes based on:
    - Team offensive and defensive capabilities
    - Player injuries to key positions
    - Team form (recent performance trends)
    - Home/Away advantage
    - Player mentality and morale
    - Head-to-head history
    """
    
    def __init__(self):
        """
        Initialize the FootballPredictionModel.
        Sets up the model, scalers, and encoders that will be used for predictions.
        """
        # Initialize the Random Forest classifier with optimal parameters
        # n_estimators: Number of trees in the forest
        # max_depth: Maximum depth of each tree to prevent overfitting
        # random_state: Ensures reproducibility of results
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            random_state=42,
            n_jobs=-1  # Use all available processors
        )
        
        # Initialize the StandardScaler to normalize feature values
        # This ensures all features are on the same scale (mean=0, std=1)
        self.scaler = StandardScaler()
        
        # Initialize the LabelEncoder to convert match outcomes to numeric values
        # Outcomes: 'Draw' -> 0, 'Loss' -> 1, 'Win' -> 2
        self.label_encoder = LabelEncoder()
        
        # Flag to track if model has been trained
        self.is_trained = False


    def create_synthetic_dataset(self, n_samples=1000):
        """
        Create a synthetic football dataset for demonstration and training.
        
        Parameters:
        -----------
        n_samples : int
            Number of training samples to generate (default: 1000)
            
        Returns:
        --------
        X : pd.DataFrame
            Features dataframe containing match characteristics
        y : pd.Series
            Target series containing match outcomes (Win/Draw/Loss)
        """
        
        # Set random seed for reproducibility
        np.random.seed(42)
        
        # Generate synthetic data for 1000 matches with various features
        data = {
            # Team offensive capability (0-100 scale): How good a team is at scoring
            'team_offensive_rating': np.random.uniform(40, 95, n_samples),
            
            # Team defensive capability (0-100 scale): How good a team is at defending
            'team_defensive_rating': np.random.uniform(40, 95, n_samples),
            
            # Opponent offensive capability
            'opponent_offensive_rating': np.random.uniform(40, 95, n_samples),
            
            # Opponent defensive capability
            'opponent_defensive_rating': np.random.uniform(40, 95, n_samples),
            
            # Number of key players injured (0-5): Critical injuries affecting performance
            # Examples: Star striker, goalkeeper, main defender
            'key_players_injured': np.random.randint(0, 6, n_samples),
            
            # Opponent key players injured
            'opponent_key_players_injured': np.random.randint(0, 6, n_samples),
            
            # Recent team form (0-100 scale): Performance in last 5 matches
            # 0 = Very poor form, 100 = Excellent form
            'team_form': np.random.uniform(20, 100, n_samples),
            
            # Recent opponent form
            'opponent_form': np.random.uniform(20, 100, n_samples),
            
            # Player mentality/morale (0-100 scale): Team spirit and confidence
            # Affected by: winning streaks, coaching changes, media pressure
            'team_morale': np.random.uniform(30, 100, n_samples),
            
            # Opponent player morale
            'opponent_morale': np.random.uniform(30, 100, n_samples),
            
            # Home advantage factor (1 = Home, 0 = Away)
            # Home teams typically have 3-5% win rate advantage
            'is_home': np.random.randint(0, 2, n_samples),
            
            # Head-to-head winning percentage (0-100): Historical performance against this opponent
            # 50% means equal record, >50% means team favored
            'head_to_head_wins': np.random.uniform(20, 80, n_samples),
            
            # Rest days before match (1-7): Recovery time since last match
            # More rest = better performance
            'rest_days': np.random.randint(1, 8, n_samples),
            
            # Team average player age (20-35): Squad maturity and experience
            'avg_team_age': np.random.uniform(22, 32, n_samples),
            
            # Opponent average player age
            'opponent_avg_age': np.random.uniform(22, 32, n_samples),
        }
        
        # Convert dictionary to pandas DataFrame
        X = pd.DataFrame(data)
        
        # Create synthetic match outcomes based on feature patterns
        # This creates realistic relationships between features and outcomes
        y = self._generate_outcomes(X)
        
        return X, y


    def _generate_outcomes(self, X: pd.DataFrame) -> pd.Series:
        """
        Generate synthetic match outcomes based on feature values.
        Uses domain knowledge about football to create realistic patterns.
        
        Parameters:
        -----------
        X : pd.DataFrame
            Features dataframe
            
        Returns:
        --------
        outcomes : pd.Series
            Match outcomes (Win/Draw/Loss)
        """
        
        # Calculate win probability based on multiple factors
        # Factor 1: Offensive advantage (team vs opponent)
        offensive_advantage = X['team_offensive_rating'] - X['opponent_offensive_rating']
        
        # Factor 2: Defensive advantage (better defense = higher win probability)
        defensive_advantage = X['team_defensive_rating'] - X['opponent_defensive_rating']
        
        # Factor 3: Injury impact (more injuries = lower win probability)
        # Each injured key player reduces win probability by ~8%
        injury_impact = (X['opponent_key_players_injured'] - X['key_players_injured']) * 8
        
        # Factor 4: Form difference (better recent form = higher win probability)
        form_advantage = (X['team_form'] - X['opponent_form']) * 0.3
        
        # Factor 5: Morale difference (higher morale = higher win probability)
        morale_advantage = (X['team_morale'] - X['opponent_morale']) * 0.2
        
        # Factor 6: Home advantage boost
        home_boost = X['is_home'] * 10
        
        # Factor 7: Head-to-head history
        # Winning percentage >50% means team is favored
        h2h_advantage = (X['head_to_head_wins'] - 50) * 0.3
        
        # Factor 8: Rest advantage
        rest_advantage = (X['rest_days'] - 3.5) * 2  # 3.5 is average rest
        
        # Calculate overall win probability (0-100)
        win_probability = (
            50 +  # Base probability (50% = equal match)
            offensive_advantage * 0.3 +
            defensive_advantage * 0.25 +
            injury_impact +
            form_advantage +
            morale_advantage +
            home_boost +
            h2h_advantage +
            rest_advantage
        )
        
        # Clip probability to reasonable range [10, 90]
        win_probability = np.clip(win_probability, 10, 90)
        
        # Generate outcomes based on calculated probabilities
        # ~30% chance of draw, rest split between win/loss based on probability
        outcomes = []
        
        for prob in win_probability:
            random_val = np.random.random() * 100
            
            # 30% chance of draw
            if random_val < 30:
                outcomes.append('Draw')
            # Remaining 70%: split between Win and Loss based on win_probability
            elif random_val < 30 + (prob * 0.7):
                outcomes.append('Win')
            else:
                outcomes.append('Loss')
        
        return pd.Series(outcomes)


    def prepare_data(self, X, y):
        """
        Prepare data for model training by scaling features and encoding labels.
        
        Parameters:
        -----------
        X : pd.DataFrame
            Feature matrix
        y : pd.Series
            Target labels (Win/Draw/Loss)
            
        Returns:
        --------
        X_scaled : np.ndarray
            Normalized feature matrix
        y_encoded : np.ndarray
            Encoded target labels (numeric)
        """
        
        # Normalize features using StandardScaler
        # This prevents features with large ranges from dominating the model
        X_scaled = self.scaler.fit_transform(X)
        
        # Encode categorical labels to numeric values
        # 'Draw' -> 0, 'Loss' -> 1, 'Win' -> 2 (sorted alphabetically)
        y_encoded = self.label_encoder.fit_transform(y)
        
        return X_scaled, y_encoded


    def train(self, X: pd.DataFrame, y: pd.Series, test_size: float = 0.2) -> Dict:
        """
        Train the football prediction model on historical match data.
        
        Parameters:
        -----------
        X : pd.DataFrame
            Feature matrix containing match characteristics
        y : pd.Series
            Target labels (Match outcomes: Win/Draw/Loss)
        test_size : float
            Proportion of data to use for testing (default: 0.2 = 20%)
            
        Returns:
        --------
        dict : Contains training statistics and model performance metrics
        """
        
        print("=" * 60)
        print("FOOTBALL PREDICTION MODEL - TRAINING PHASE")
        print("=" * 60)
        
        # Prepare data: scale features and encode labels
        X_scaled, y_encoded = self.prepare_data(X, y)
        
        # Split data into training (80%) and testing (20%) sets
        # random_state ensures reproducibility
        X_train, X_test, y_train, y_test = train_test_split(
            X_scaled, y_encoded, test_size=test_size, random_state=42, stratify=y_encoded
        )
        
        print(f"\nDataset Information:")
        print(f"  Total samples: {len(X)}")
        print(f"  Training samples: {len(X_train)}")
        print(f"  Testing samples: {len(X_test)}")
        
        # Train the Random Forest model on training data
        print("\nTraining Random Forest Classifier...")
        self.model.fit(X_train, y_train)
        
        # Mark model as trained
        self.is_trained = True
        
        # Make predictions on test set
        y_pred = self.model.predict(X_test)
        
        # Calculate accuracy score
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n[OK] Model training completed!")
        print(f"  Test Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
        
        # Display detailed classification metrics
        print("\nDetailed Classification Metrics:")
        print("-" * 60)
        print(classification_report(
            y_test, y_pred, 
            target_names=self.label_encoder.classes_
        ))
        
        # Display confusion matrix
        cm = confusion_matrix(y_test, y_pred)
        print("Confusion Matrix:")
        print(f"  {'Draw':>8} {'Loss':>8} {'Win':>8}")
        for i, row in enumerate(cm):
            print(f"  {row[0]:>8} {row[1]:>8} {row[2]:>8}")
        
        # Feature importance analysis
        print("\nTop 5 Most Important Features for Predictions:")
        print("-" * 60)
        feature_importance = pd.DataFrame({
            'feature': X.columns,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        for idx, row in feature_importance.head(5).iterrows():
            print(f"  {row['feature']:.<40} {row['importance']:.4f}")
        
        return {
            'accuracy': accuracy,
            'train_size': len(X_train),
            'test_size': len(X_test),
            'confusion_matrix': cm
        }


    @overload
    def predict(self, X_new: Dict) -> Dict: ...

    @overload
    def predict(self, X_new: pd.DataFrame) -> Union[Dict, List[Dict]]: ...

    def predict(self, X_new: Union[Dict, pd.DataFrame]) -> Union[Dict, List[Dict]]:
        """
        Make predictions on new match data.
        
        Parameters:
        -----------
        X_new : pd.DataFrame or dict
            New match data with same features as training data
            Can be a single match (dict) or multiple matches (DataFrame)
            
        Returns:
        --------
        predictions : dict or list of dict
            Predicted outcomes with confidence scores.
            For single match: dict with keys 'prediction', 'confidence', 'probabilities'
            For multiple matches: list of dicts
        """
        
        # Check if model has been trained
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions!")
        
        # Handle dictionary input (single match)
        if isinstance(X_new, dict):
            X_new = pd.DataFrame([X_new])
        
        # Scale the new data using the same scaler
        X_scaled = self.scaler.transform(X_new)
        
        # Get predictions
        predictions = self.model.predict(X_scaled)
        
        # Get prediction probabilities for confidence scores
        probabilities = self.model.predict_proba(X_scaled)
        
        # Convert numeric predictions back to labels
        pred_labels = self.label_encoder.inverse_transform(predictions)
        
        # Create results list
        results = []
        
        for i, pred in enumerate(pred_labels):
            # Get confidence (probability of predicted class)
            confidence = probabilities[i][predictions[i]]
            
            results.append({
                'prediction': pred,
                'confidence': float(confidence),
                'probabilities': {
                    'Draw': float(probabilities[i][0]),
                    'Loss': float(probabilities[i][1]),
                    'Win': float(probabilities[i][2])
                }
            })
        
        return results[0] if len(results) == 1 else results


    def save_model(self, filepath: str = 'football_model.pkl') -> None:
        """
        Save trained model to disk for later use.
        
        Parameters:
        -----------
        filepath : str
            Path where model will be saved (default: 'football_model.pkl')
        """
        
        if not self.is_trained:
            raise ValueError("Cannot save untrained model!")
        
        # Save model components using joblib
        joblib.dump({
            'model': self.model,
            'scaler': self.scaler,
            'label_encoder': self.label_encoder
        }, filepath)
        
        print(f"[OK] Model saved to {filepath}")


    def load_model(self, filepath: str = 'football_model.pkl') -> None:
        """
        Load previously trained model from disk.
        
        Parameters:
        -----------
        filepath : str
            Path to saved model file
        """
        
        # Load model components
        components = joblib.load(filepath)
        
        self.model = components['model']
        self.scaler = components['scaler']
        self.label_encoder = components['label_encoder']
        self.is_trained = True
        
        print(f"[OK] Model loaded from {filepath}")


def main():
    """
    Main function to demonstrate the football prediction model.
    Creates synthetic data, trains the model, and makes sample predictions.
    """
    
    print("\n")
    print("=" * 60)
    print("   FOOTBALL MATCH PREDICTION MODEL - DEMONSTRATION   ".center(60))
    print("=" * 60)
    
    # Initialize the prediction model
    predictor = FootballPredictionModel()
    
    # Step 1: Create synthetic training data
    print("\n[Step 1] Creating Synthetic Dataset...")
    X, y = predictor.create_synthetic_dataset(n_samples=1000)
    print(f"[OK] Generated {len(X)} training samples")
    print(f"[OK] Sample features shape: {X.shape}")
    print(f"\nFirst few training samples:")
    print(X.head(3))
    
    # Step 2: Train the model
    print("\n[Step 2] Training the Model...")
    training_stats = predictor.train(X, y)
    
    # Step 3: Make sample predictions
    print("\n[Step 3] Making Sample Predictions...")
    print("-" * 60)
    
    # Example 1: Home team with strong form and few injuries
    sample_match_1 = {
        'team_offensive_rating': 85,      # Strong offensive capability
        'team_defensive_rating': 78,      # Good defense
        'opponent_offensive_rating': 65,  # Weaker opponent
        'opponent_defensive_rating': 70,  # Average defense
        'key_players_injured': 1,         # Only 1 key player injured
        'opponent_key_players_injured': 3,  # Opponent has 3 injuries
        'team_form': 85,                  # Excellent recent form
        'opponent_form': 55,              # Poor opponent form
        'team_morale': 90,                # High morale
        'opponent_morale': 40,            # Low opponent morale
        'is_home': 1,                     # Home advantage
        'head_to_head_wins': 65,          # Winning record vs this opponent
        'rest_days': 6,                   # Well rested
        'avg_team_age': 26,               # Mature squad
        'opponent_avg_age': 24,           # Young opponent
    }
    
    print("\nMatch 1: Strong Home Team vs Weak Away Team")
    print("  Team Features: High offense (85), good defense (78), excellent form (85)")
    print("  Opponent: Weak (65 offense), poor form (55)")
    print("  Conditions: Home advantage, high morale, well rested")
    
    result_1 = predictor.predict(sample_match_1)
    print(f"\n  Prediction: {result_1['prediction'].upper()}")
    print(f"  Confidence: {result_1['confidence']*100:.2f}%")
    print(f"  Probability Distribution:")
    for outcome, prob in result_1['probabilities'].items():
        print(f"    {outcome}: {prob*100:.2f}%")
    
    # Example 2: Evenly matched teams
    sample_match_2 = {
        'team_offensive_rating': 72,
        'team_defensive_rating': 75,
        'opponent_offensive_rating': 71,
        'opponent_defensive_rating': 76,
        'key_players_injured': 2,
        'opponent_key_players_injured': 2,
        'team_form': 65,
        'opponent_form': 66,
        'team_morale': 70,
        'opponent_morale': 68,
        'is_home': 0,                     # Away game
        'head_to_head_wins': 50,          # Equal history
        'rest_days': 3,
        'avg_team_age': 27,
        'opponent_avg_age': 27,
    }
    
    print("\n" + "-" * 60)
    print("\nMatch 2: Evenly Matched Teams (Away Game)")
    print("  Both teams have similar ratings (71-72 offense, 75-76 defense)")
    print("  Similar injury count and morale")
    print("  Conditions: Away game, equal history")
    
    result_2 = predictor.predict(sample_match_2)
    print(f"\n  Prediction: {result_2['prediction'].upper()}")
    print(f"  Confidence: {result_2['confidence']*100:.2f}%")
    print(f"  Probability Distribution:")
    for outcome, prob in result_2['probabilities'].items():
        print(f"    {outcome}: {prob*100:.2f}%")
    
    # Save the trained model
    print("\n[Step 4] Saving Model...")
    predictor.save_model('football_prediction_model.pkl')
    
    print("\n" + "=" * 60)
    print("MODEL TRAINING AND DEMONSTRATION COMPLETE!")
    print("=" * 60)
    print("\nModel Information:")
    print(f"  • Algorithm: Random Forest Classifier (100 trees)")
    print(f"  • Training Accuracy: {training_stats['accuracy']*100:.2f}%")
    print(f"  • Training Samples: {training_stats['train_size']}")
    print(f"  • Testing Samples: {training_stats['test_size']}")
    print(f"  • Model saved as: football_prediction_model.pkl")
    print("\nTo use the model for new predictions:")
    print("  1. Create a dictionary with match features")
    print("  2. Call predictor.predict(match_dict)")
    print("  3. Interpret the confidence scores and probabilities")


if __name__ == "__main__":
    main()
