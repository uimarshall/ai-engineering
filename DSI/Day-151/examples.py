"""
Football Prediction Model - Usage Examples
This script demonstrates different ways to use the prediction model
"""

from football_prediction_model import FootballPredictionModel
import pandas as pd


def example_1_single_prediction():
    """
    Example 1: Make a single match prediction
    Scenario: Strong home team vs weak away team
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: Predicting a Single Match")
    print("="*70)
    
    # Initialize model
    model = FootballPredictionModel()
    
    # Generate and train on synthetic data
    print("\nGenerating training data...")
    X, y = model.create_synthetic_dataset(n_samples=500)
    
    print("Training model...")
    model.train(X, y)
    
    # Define a strong home team vs weak away team
    strong_home_team = {
        'team_offensive_rating': 88,      # Excellent offense
        'team_defensive_rating': 82,      # Strong defense
        'opponent_offensive_rating': 58,  # Weak offense
        'opponent_defensive_rating': 62,  # Weak defense
        'key_players_injured': 0,         # No injuries
        'opponent_key_players_injured': 2,  # Opponent has injuries
        'team_form': 90,                  # Excellent form
        'opponent_form': 35,              # Poor form
        'team_morale': 95,                # Very high morale
        'opponent_morale': 30,            # Low morale
        'is_home': 1,                     # Home game
        'head_to_head_wins': 70,          # Strong history
        'rest_days': 7,                   # Well rested
        'avg_team_age': 26,               # Mature squad
        'opponent_avg_age': 23,           # Young squad
    }
    
    # Make prediction
    print("\n" + "-"*70)
    print("MATCH: Strong Home Team vs Weak Away Team")
    print("-"*70)
    result = model.predict(strong_home_team)
    
    print(f"\nTeam Status:")
    print(f"  Offensive Rating: 88/100 (Excellent)")
    print(f"  Defensive Rating: 82/100 (Strong)")
    print(f"  Current Form: 90/100 (Excellent)")
    print(f"  Morale: 95/100 (Very High)")
    print(f"  Home Advantage: Yes")
    
    print(f"\nOpponent Status:")
    print(f"  Offensive Rating: 58/100 (Weak)")
    print(f"  Defensive Rating: 62/100 (Weak)")
    print(f"  Current Form: 35/100 (Poor)")
    print(f"  Morale: 30/100 (Low)")
    print(f"  Key Players Injured: 2")
    
    print(f"\n[PREDICTION RESULT]")
    print(f"  Predicted Outcome: {result['prediction'].upper()}")
    print(f"  Confidence Level: {result['confidence']*100:.2f}%")
    print(f"  \nProbability Distribution:")
    print(f"    - Win:  {result['probabilities']['Win']*100:>6.2f}%")
    print(f"    - Draw: {result['probabilities']['Draw']*100:>6.2f}%")
    print(f"    - Loss: {result['probabilities']['Loss']*100:>6.2f}%")
    
    if result['confidence'] > 0.75:
        print(f"\n  [RECOMMENDATION] High confidence prediction - Good for betting!")
    elif result['confidence'] > 0.50:
        print(f"\n  [RECOMMENDATION] Moderate confidence - Consider carefully")
    else:
        print(f"\n  [RECOMMENDATION] Low confidence - Too uncertain, avoid betting")


def example_2_evenly_matched():
    """
    Example 2: Evenly matched teams prediction
    Shows how the model handles uncertain scenarios
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: Evenly Matched Teams (Difficult to Predict)")
    print("="*70)
    
    model = FootballPredictionModel()
    X, y = model.create_synthetic_dataset(n_samples=500)
    model.train(X, y)
    
    # Define two evenly matched teams
    even_match = {
        'team_offensive_rating': 73,
        'team_defensive_rating': 75,
        'opponent_offensive_rating': 74,
        'opponent_defensive_rating': 76,
        'key_players_injured': 1,
        'opponent_key_players_injured': 1,
        'team_form': 68,
        'opponent_form': 67,
        'team_morale': 70,
        'opponent_morale': 71,
        'is_home': 0,                     # Away game
        'head_to_head_wins': 50,          # Equal history
        'rest_days': 4,                   # Normal rest
        'avg_team_age': 27,
        'opponent_avg_age': 27,
    }
    
    print("\n" + "-"*70)
    print("MATCH: Evenly Matched Teams (Away Game)")
    print("-"*70)
    result = model.predict(even_match)
    
    print(f"\nBoth Teams Have Similar Stats:")
    print(f"  Offensive Ratings: 73 vs 74 (almost equal)")
    print(f"  Defensive Ratings: 75 vs 76 (almost equal)")
    print(f"  Current Form: 68 vs 67 (almost equal)")
    print(f"  Morale: 70 vs 71 (almost equal)")
    print(f"  Squad Age: 27 vs 27 (same)")
    
    print(f"\n[PREDICTION RESULT]")
    print(f"  Predicted Outcome: {result['prediction'].upper()}")
    print(f"  Confidence Level: {result['confidence']*100:.2f}%")
    print(f"  \nProbability Distribution:")
    print(f"    - Win:  {result['probabilities']['Win']*100:>6.2f}%")
    print(f"    - Draw: {result['probabilities']['Draw']*100:>6.2f}%")
    print(f"    - Loss: {result['probabilities']['Loss']*100:>6.2f}%")
    
    print(f"\n  [RECOMMENDATION] Low confidence - Match too close to call!")
    print(f"                   All outcomes have similar probability (~33% each)")


def example_3_batch_predictions():
    """
    Example 3: Make multiple predictions at once
    Useful for predicting an entire matchday or season
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: Batch Predictions (Multiple Matches)")
    print("="*70)
    
    model = FootballPredictionModel()
    X, y = model.create_synthetic_dataset(n_samples=500)
    model.train(X, y)
    
    # Create a DataFrame with multiple matches
    matches_data = pd.DataFrame([
        {
            'team_offensive_rating': 85, 'team_defensive_rating': 78,
            'opponent_offensive_rating': 65, 'opponent_defensive_rating': 70,
            'key_players_injured': 1, 'opponent_key_players_injured': 3,
            'team_form': 85, 'opponent_form': 55, 'team_morale': 90,
            'opponent_morale': 40, 'is_home': 1, 'head_to_head_wins': 65,
            'rest_days': 6, 'avg_team_age': 26, 'opponent_avg_age': 24,
        },
        {
            'team_offensive_rating': 72, 'team_defensive_rating': 75,
            'opponent_offensive_rating': 71, 'opponent_defensive_rating': 76,
            'key_players_injured': 2, 'opponent_key_players_injured': 2,
            'team_form': 65, 'opponent_form': 66, 'team_morale': 70,
            'opponent_morale': 68, 'is_home': 0, 'head_to_head_wins': 50,
            'rest_days': 3, 'avg_team_age': 27, 'opponent_avg_age': 27,
        },
        {
            'team_offensive_rating': 60, 'team_defensive_rating': 55,
            'opponent_offensive_rating': 80, 'opponent_defensive_rating': 85,
            'key_players_injured': 3, 'opponent_key_players_injured': 0,
            'team_form': 40, 'opponent_form': 80, 'team_morale': 35,
            'opponent_morale': 90, 'is_home': 1, 'head_to_head_wins': 30,
            'rest_days': 2, 'avg_team_age': 29, 'opponent_avg_age': 25,
        }
    ])
    
    print("\nPredicting outcomes for 3 matches...")
    predictions = model.predict(matches_data)
    
    # Display results
    print("\n" + "-"*70)
    print(f"{'Match':<10} {'Prediction':<12} {'Confidence':<15} {'Probabilities':<40}")
    print("-"*70)
    
    for i, pred in enumerate(predictions, 1):
        confidence_pct = pred['confidence'] * 100
        probs = pred['probabilities']
        
        prob_str = f"W:{probs['Win']*100:.0f}% D:{probs['Draw']*100:.0f}% L:{probs['Loss']*100:.0f}%"
        
        print(f"Match {i:<4} {pred['prediction']:<12} {confidence_pct:>6.2f}%        {prob_str}")
    
    print("-"*70)


def example_4_load_existing_model():
    """
    Example 4: Load a pre-trained model from disk
    This is useful for production scenarios where you've already trained the model
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: Using Pre-trained Model")
    print("="*70)
    
    try:
        # Load existing trained model
        model = FootballPredictionModel()
        model.load_model('football_prediction_model.pkl')
        
        print("\n[OK] Model loaded successfully from disk!")
        
        # Use the existing model for predictions
        test_match = {
            'team_offensive_rating': 80, 'team_defensive_rating': 75,
            'opponent_offensive_rating': 68, 'opponent_defensive_rating': 72,
            'key_players_injured': 1, 'opponent_key_players_injured': 2,
            'team_form': 80, 'opponent_form': 60, 'team_morale': 85,
            'opponent_morale': 50, 'is_home': 1, 'head_to_head_wins': 60,
            'rest_days': 5, 'avg_team_age': 26, 'opponent_avg_age': 25,
        }
        
        result = model.predict(test_match)
        
        print("\n" + "-"*70)
        print("MATCH PREDICTION USING LOADED MODEL")
        print("-"*70)
        print(f"  Prediction: {result['prediction'].upper()}")
        print(f"  Confidence: {result['confidence']*100:.2f}%")
        print(f"  Win Probability: {result['probabilities']['Win']*100:.2f}%")
        
    except FileNotFoundError:
        print("\n[WARNING] Pre-trained model not found. Run the main script first to create it.")
        print("         Run: python football_prediction_model.py")


def example_5_save_model():
    """
    Example 5: Train and save a model for later use
    """
    print("\n" + "="*70)
    print("EXAMPLE 5: Training and Saving a Model")
    print("="*70)
    
    model = FootballPredictionModel()
    
    print("\nGenerating 500 training samples...")
    X, y = model.create_synthetic_dataset(n_samples=500)
    
    print("Training model...")
    model.train(X, y)
    
    # Save the trained model
    model.save_model('my_football_model.pkl')
    print("\n[OK] Model saved to 'my_football_model.pkl'")
    
    # Now you can load it later:
    print("\nLoading the saved model...")
    new_model = FootballPredictionModel()
    new_model.load_model('my_football_model.pkl')
    
    print("[OK] Model loaded successfully!")
    print("     You can now use it to make predictions without retraining")


if __name__ == "__main__":
    """
    Main entry point - runs all examples
    """
    
    print("\n")
    print("#"*70)
    print("# FOOTBALL PREDICTION MODEL - USAGE EXAMPLES")
    print("#"*70)
    
    # Run all examples
    example_1_single_prediction()
    example_2_evenly_matched()
    example_3_batch_predictions()
    example_4_load_existing_model()
    example_5_save_model()
    
    print("\n" + "="*70)
    print("ALL EXAMPLES COMPLETED!")
    print("="*70)
    print("\nFor more information, see FOOTBALL_MODEL_DOCUMENTATION.md")
    print("\n")
