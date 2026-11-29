"""
Keras Neural Networks Tutorial - Practical Examples
This file contains working examples for binary classification, 
multi-class classification, and regression using Keras.
"""

import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from tensorflow import keras
from tensorflow.keras import layers


# ============================================================================
# EXAMPLE 1: SIMPLE BINARY CLASSIFICATION WITH KERAS
# ============================================================================

def example_1_binary_classification():
    """
    Example 1: Binary Classification
    Predicting whether a point belongs to class 0 or class 1
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: BINARY CLASSIFICATION WITH KERAS")
    print("="*70)
    
    # Set random seed for reproducibility
    np.random.seed(42)
    
    # Step 1: Create synthetic data for binary classification
    # Generate 100 random samples with 20 features each
    X_train = np.random.rand(100, 20)
    # Generate random binary labels (0 or 1) for each sample
    y_train = np.random.randint(0, 2, 100)
    
    print(f"Training data shape: {X_train.shape}")  # (100, 20)
    print(f"Training labels shape: {y_train.shape}")  # (100,)
    
    # Step 2: Build a Sequential model
    # Sequential means layers are stacked one after another
    model = keras.Sequential([
        # First dense (fully connected) layer with 64 neurons
        # Input shape is 20 (number of features)
        # relu activation adds non-linearity
        layers.Dense(64, activation='relu', input_shape=(20,)),
        
        # Second dense layer with 32 neurons
        layers.Dense(32, activation='relu'),
        
        # Output layer with 1 neuron
        # Sigmoid activation outputs probability between 0 and 1
        layers.Dense(1, activation='sigmoid')
    ])
    
    # Step 3: Compile the model
    # Specify loss function, optimizer, and metrics to track
    model.compile(
        # Binary crossentropy is used for binary classification
        loss='binary_crossentropy',
        # Adam optimizer adaptively adjusts learning rates
        optimizer='adam',
        # Track accuracy during training
        metrics=['accuracy']
    )
    
    # Print model architecture
    print("\nModel Architecture:")
    model.summary()
    
    # Step 4: Train (fit) the model
    # Feed training data to the model for 10 epochs (iterations through data)
    # batch_size=32 means 32 samples are processed at a time
    history = model.fit(
        X_train, 
        y_train, 
        epochs=10, 
        batch_size=32,
        verbose=1  # Print progress
    )
    
    # Step 5: Make predictions
    # Use first 5 samples to demonstrate prediction
    predictions = model.predict(X_train[:5])
    print("\nPredictions for first 5 samples:")
    # Round to get binary predictions (0 or 1)
    for i, pred in enumerate(predictions):
        print(f"Sample {i+1}: {pred[0]:.4f} -> {'Class 1' if pred[0] > 0.5 else 'Class 0'}")
    
    # Step 6: Evaluate model on training data
    # Calculate loss and accuracy
    train_loss, train_accuracy = model.evaluate(X_train, y_train, verbose=0)
    print(f"\nTrain Loss: {train_loss:.4f}")
    print(f"Train Accuracy: {train_accuracy:.2%}")


# ============================================================================
# EXAMPLE 2: MULTI-CLASS CLASSIFICATION WITH IRIS DATASET
# ============================================================================

def example_2_multiclass_classification():
    """
    Example 2: Multi-class Classification using Iris Dataset
    Predict which of 3 iris species based on flower measurements
    """
    print("\n" + "="*70)
    print("EXAMPLE 2: MULTI-CLASS CLASSIFICATION (IRIS DATASET)")
    print("="*70)
    
    # Step 1: Load the Iris dataset
    # Contains 150 samples of iris flowers with 4 features each
    # 3 classes: setosa, versicolor, virginica
    iris = load_iris()
    X = iris.data  # Features (150, 4)
    y = iris.target  # Labels (150,) with values 0, 1, 2
    
    print(f"Dataset shape: {X.shape}")
    print(f"Number of classes: {len(np.unique(y))}")
    print(f"Class labels: {iris.target_names}")
    
    # Step 2: Split data into training and testing sets
    # test_size=0.2 means 20% of data is used for testing
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Step 3: Normalize features
    # Standardization makes features have mean=0 and std=1
    # This helps the model train faster and more reliably
    scaler = StandardScaler()
    # Fit scaler on training data to learn the statistics
    X_train = scaler.fit_transform(X_train)
    # Apply same transformation to test data
    X_test = scaler.transform(X_test)
    
    print(f"\nTrain set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    # Step 4: Build the model
    model = keras.Sequential([
        # Input layer with 4 features
        layers.Dense(64, activation='relu', input_shape=(4,)),
        
        # Dropout layer randomly deactivates 20% of neurons during training
        # This helps prevent overfitting
        layers.Dropout(0.2),
        
        # Hidden layer with 32 neurons
        layers.Dense(32, activation='relu'),
        
        # Output layer with 3 neurons (one for each class)
        # Softmax ensures output sums to 1 (probability distribution)
        layers.Dense(3, activation='softmax')
    ])
    
    # Step 5: Compile the model
    model.compile(
        # sparse_categorical_crossentropy for multi-class with integer labels
        loss='sparse_categorical_crossentropy',
        optimizer='adam',
        metrics=['accuracy']
    )
    
    print("\nModel Architecture:")
    model.summary()
    
    # Step 6: Train the model
    # validation_split=0.2 uses 20% of training data for validation
    history = model.fit(
        X_train, 
        y_train, 
        epochs=20, 
        validation_split=0.2,
        batch_size=8,
        verbose=1
    )
    
    # Step 7: Evaluate on test set
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy:.2%}")
    
    # Step 8: Make predictions on test samples
    predictions = model.predict(X_test[:5])
    # Get the class with highest probability
    predicted_classes = np.argmax(predictions, axis=1)
    
    print("\nPredictions vs Actual for first 5 test samples:")
    for i in range(5):
        pred_class = predicted_classes[i]
        actual_class = y_test[i]
        pred_name = iris.target_names[pred_class]
        actual_name = iris.target_names[actual_class]
        confidence = np.max(predictions[i])
        print(f"Predicted: {pred_name} (confidence: {confidence:.2%}) | Actual: {actual_name}")
    
    # Step 9: Plot training history
    plot_training_history(history, "Multi-class Classification")


# ============================================================================
# EXAMPLE 3: REGRESSION WITH KERAS
# ============================================================================

def example_3_regression():
    """
    Example 3: Regression
    Predict continuous values (house prices, temperature, etc.)
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: REGRESSION WITH KERAS")
    print("="*70)
    
    # Set random seed
    np.random.seed(42)
    
    # Step 1: Create synthetic regression data
    # Generate 100 samples with 10 features each
    X_train = np.random.rand(100, 10)
    # Create target values as a linear combination of features plus noise
    # This simulates real-world data with some randomness
    y_train = 3 * X_train.sum(axis=1) + np.random.normal(0, 0.5, 100)
    
    # Create test data the same way
    X_test = np.random.rand(20, 10)
    y_test = 3 * X_test.sum(axis=1) + np.random.normal(0, 0.5, 20)
    
    print(f"Training data shape: {X_train.shape}")
    print(f"Target values range: [{y_train.min():.2f}, {y_train.max():.2f}]")
    
    # Step 2: Build regression model
    model = keras.Sequential([
        # Dense layers for regression (same structure as classification)
        layers.Dense(64, activation='relu', input_shape=(10,)),
        layers.Dropout(0.2),
        layers.Dense(32, activation='relu'),
        
        # Output layer with 1 neuron and LINEAR activation
        # Linear activation allows any real-valued output
        # (unlike sigmoid which restricts to 0-1)
        layers.Dense(1, activation='linear')
    ])
    
    # Step 3: Compile model for regression
    model.compile(
        # MSE (Mean Squared Error) is standard loss for regression
        # Penalizes large errors more heavily than small ones
        loss='mse',
        optimizer='adam',
        # MAE (Mean Absolute Error) is easier to interpret
        metrics=['mae']  # Mean Absolute Error
    )
    
    print("\nModel Architecture:")
    model.summary()
    
    # Step 4: Train the model
    history = model.fit(
        X_train, 
        y_train, 
        epochs=20,
        batch_size=16,
        validation_split=0.2,
        verbose=1
    )
    
    # Step 5: Evaluate on test set
    test_loss, test_mae = model.evaluate(X_test, y_test, verbose=0)
    print(f"\nTest Loss (MSE): {test_loss:.4f}")
    print(f"Test MAE: {test_mae:.4f}")
    
    # Step 6: Make predictions
    y_pred = model.predict(X_test[:5])
    print("\nPredictions vs Actual for first 5 test samples:")
    for i in range(5):
        print(f"Predicted: {y_pred[i][0]:.2f} | Actual: {y_test[i]:.2f} | Error: {abs(y_pred[i][0] - y_test[i]):.2f}")
    
    # Step 7: Plot training history
    plot_training_history(history, "Regression")


# ============================================================================
# EXAMPLE 4: CUSTOM TRAINING LOOP (ADVANCED)
# ============================================================================

def example_4_custom_training_loop():
    """
    Example 4: Custom Training Loop
    Shows how to manually implement training for more control
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: CUSTOM TRAINING LOOP (ADVANCED)")
    print("="*70)
    
    # Step 1: Prepare data
    np.random.seed(42)
    X_train = np.random.rand(100, 10)
    y_train = np.random.randint(0, 2, 100)
    
    # Step 2: Define the model
    model = keras.Sequential([
        layers.Dense(32, activation='relu', input_shape=(10,)),
        layers.Dense(16, activation='relu'),
        layers.Dense(1, activation='sigmoid')
    ])
    
    # Step 3: Create loss and optimizer objects
    loss_fn = keras.losses.BinaryCrossentropy()
    optimizer = keras.optimizers.Adam(learning_rate=0.001)
    
    # Step 4: Compile model (still need this for some features)
    model.compile(optimizer=optimizer, loss=loss_fn)
    
    print("Starting custom training loop...")
    
    # Step 5: Custom training loop
    # This gives you complete control over the training process
    for epoch in range(5):
        # Shuffle data
        indices = np.random.permutation(len(X_train))
        X_train = X_train[indices]
        y_train = y_train[indices]
        
        # Mini-batch training
        batch_size = 32
        epoch_loss = 0
        
        for i in range(0, len(X_train), batch_size):
            # Get batch
            X_batch = X_train[i:i+batch_size]
            y_batch = y_train[i:i+batch_size]
            
            # Use GradientTape to record operations for automatic differentiation
            with tf.GradientTape() as tape:
                # Forward pass: compute predictions
                y_pred = model(X_batch)
                # Compute loss
                loss = loss_fn(y_batch, y_pred)
            
            # Backward pass: compute gradients
            gradients = tape.gradient(loss, model.trainable_weights)
            # Update weights using optimizer
            optimizer.apply_gradients(zip(gradients, model.trainable_weights))
            
            epoch_loss += loss.numpy()
        
        # Print average loss for epoch
        avg_loss = epoch_loss / (len(X_train) // batch_size)
        print(f"Epoch {epoch+1}/5, Loss: {avg_loss:.4f}")
    
    print("\nCustom training loop completed!")


# ============================================================================
# HELPER FUNCTION: PLOT TRAINING HISTORY
# ============================================================================

def plot_training_history(history, title):
    """
    Helper function to visualize training progress
    
    Parameters:
    history: Training history object from model.fit()
    title: Title for the plot
    """
    # Create figure with subplots
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    
    # Plot 1: Loss over epochs
    axes[0].plot(history.history['loss'], label='Train Loss', marker='o')
    if 'val_loss' in history.history:
        axes[0].plot(history.history['val_loss'], label='Validation Loss', marker='s')
    axes[0].set_xlabel('Epoch')
    axes[0].set_ylabel('Loss')
    axes[0].set_title(f'{title} - Loss')
    axes[0].legend()
    axes[0].grid(True)
    
    # Plot 2: Accuracy over epochs (if available)
    if 'accuracy' in history.history:
        axes[1].plot(history.history['accuracy'], label='Train Accuracy', marker='o')
        if 'val_accuracy' in history.history:
            axes[1].plot(history.history['val_accuracy'], label='Validation Accuracy', marker='s')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Accuracy')
        axes[1].set_title(f'{title} - Accuracy')
        axes[1].legend()
        axes[1].grid(True)
    
    plt.tight_layout()
    # Uncomment to save: plt.savefig(f'{title.replace(" ", "_")}_training.png')
    # plt.show()


# ============================================================================
# IMPORT TENSORFLOW FOR CUSTOM TRAINING LOOP
# ============================================================================

import tensorflow as tf


# ============================================================================
# MAIN: RUN ALL EXAMPLES
# ============================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("KERAS NEURAL NETWORKS TUTORIAL - ALL EXAMPLES")
    print("#"*70)
    
    # Run all examples
    example_1_binary_classification()
    example_2_multiclass_classification()
    example_3_regression()
    # example_4_custom_training_loop()  # Uncomment to run advanced example
    
    print("\n" + "#"*70)
    print("ALL EXAMPLES COMPLETED!")
    print("#"*70)
    print("\nKey Takeaways:")
    print("1. Use Sequential API for simple models")
    print("2. Use relu for hidden layers, sigmoid for binary, softmax for multi-class")
    print("3. Always normalize input features")
    print("4. Use validation split to monitor overfitting")
    print("5. Adjust hyperparameters (epochs, batch_size, learning_rate) based on results")
