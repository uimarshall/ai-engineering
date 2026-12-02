"""
CNN_BASICS_code.py

Comprehensive CNN Tutorial with Practical Examples
This script demonstrates:
1. Loading and preprocessing MNIST data
2. Building a CNN from scratch
3. Training and evaluating the model
4. Making predictions on new data
5. Visualizing results

Author: AI Assistant
Date: 2024
"""

# ============================================================================
# SECTION 1: IMPORTS
# ============================================================================

import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.datasets import mnist
from tensorflow.keras.utils import to_categorical
from sklearn.metrics import confusion_matrix, classification_report
import seaborn as sns

print("TensorFlow version:", tf.__version__)


# ============================================================================
# SECTION 2: DATA LOADING AND PREPROCESSING
# ============================================================================

def load_and_preprocess_data():
    """
    Load MNIST dataset and preprocess it for CNN training.
    
    MNIST: Modified National Institute of Standards and Technology database
    - 60,000 training images
    - 10,000 test images
    - 28x28 grayscale images
    - 10 classes (digits 0-9)
    
    Returns:
        x_train: Training images normalized to [0, 1]
        y_train: Training labels one-hot encoded
        x_test: Test images normalized to [0, 1]
        y_test: Test labels one-hot encoded
    """
    
    # Load the MNIST dataset from Keras
    # This downloads ~11MB of data if not already cached
    (x_train, y_train), (x_test, y_test) = mnist.load_data()
    
    # Print original data shapes
    print("=" * 70)
    print("STEP 1: DATA LOADING")
    print("=" * 70)
    print(f"Original training data shape: {x_train.shape}")  # (60000, 28, 28)
    print(f"Original test data shape: {x_test.shape}")        # (10000, 28, 28)
    print(f"Original training labels shape: {y_train.shape}") # (60000,)
    
    # ========================================================================
    # Normalization: Convert pixel values from [0, 255] to [0, 1]
    # ========================================================================
    # This is crucial for neural networks as it helps with:
    # - Faster convergence during training
    # - Better numerical stability
    # - Prevents vanishing/exploding gradients
    
    x_train = x_train.astype("float32") / 255.0  # Convert dtype and normalize
    x_test = x_test.astype("float32") / 255.0
    
    print(f"\nNormalized training data - Min: {x_train.min()}, Max: {x_train.max()}")
    print(f"Normalized test data - Min: {x_test.min()}, Max: {x_test.max()}")
    
    # ========================================================================
    # Reshape: Add channel dimension for CNN
    # ========================================================================
    # CNNs expect input shape: (num_samples, height, width, channels)
    # For grayscale images, channels = 1
    # np.expand_dims adds a new dimension at position -1 (last position)
    
    x_train = np.expand_dims(x_train, -1)  # (60000, 28, 28) → (60000, 28, 28, 1)
    x_test = np.expand_dims(x_test, -1)    # (10000, 28, 28) → (10000, 28, 28, 1)
    
    print(f"\nAfter reshaping (added channel dimension):")
    print(f"Training data shape: {x_train.shape}")  # (60000, 28, 28, 1)
    print(f"Test data shape: {x_test.shape}")        # (10000, 28, 28, 1)
    
    # ========================================================================
    # One-Hot Encoding: Convert class labels to categorical format
    # ========================================================================
    # Converts: 0 → [1,0,0,0,0,0,0,0,0,0]
    #           1 → [0,1,0,0,0,0,0,0,0,0]
    #           etc.
    # This is required for categorical_crossentropy loss function
    
    y_train = to_categorical(y_train, 10)  # 10 classes (digits 0-9)
    y_test = to_categorical(y_test, 10)
    
    print(f"\nAfter one-hot encoding:")
    print(f"Training labels shape: {y_train.shape}")  # (60000, 10)
    print(f"Test labels shape: {y_test.shape}")        # (10000, 10)
    print(f"Example label (digit 5): {y_train[12345]}")  # Will show one-hot vector
    
    return x_train, y_train, x_test, y_test


# ============================================================================
# SECTION 3: CNN MODEL ARCHITECTURE
# ============================================================================

def build_cnn_model():
    """
    Build a Convolutional Neural Network for MNIST digit classification.
    
    Architecture:
    - Input: 28×28×1 grayscale images
    - Conv1: 32 filters, 3×3 kernel, ReLU activation
    - Pool1: 2×2 max pooling (reduces to 14×14)
    - Conv2: 64 filters, 3×3 kernel, ReLU activation
    - Pool2: 2×2 max pooling (reduces to 7×7)
    - Flatten: Convert 2D feature maps to 1D vector
    - Dense1: 128 units, ReLU activation
    - Dropout: 50% dropout to prevent overfitting
    - Dense2: 10 units (output), Softmax activation
    
    Returns:
        model: Compiled Keras Sequential model
    """
    
    print("\n" + "=" * 70)
    print("STEP 2: BUILDING CNN MODEL")
    print("=" * 70)
    
    # Create a Sequential model (layers stacked linearly)
    model = keras.Sequential(
        name="CNN_MNIST"  # Name the model for reference
    )
    
    # ========================================================================
    # LAYER 1: First Convolutional Layer
    # ========================================================================
    # Conv2D parameters:
    # - 32: Number of filters (kernels) to learn
    # - (3, 3): Size of each filter (3×3 pixels)
    # - activation="relu": Rectified Linear Unit activation (max(0, x))
    # - input_shape=(28, 28, 1): Input shape (height, width, channels)
    # - padding="same": Zero-padding to keep same spatial dimensions
    
    model.add(
        layers.Conv2D(
            filters=32,
            kernel_size=(3, 3),
            activation="relu",
            input_shape=(28, 28, 1),
            padding="same",
            name="Conv1"
        )
    )
    # Output shape: (28, 28, 32) - 32 feature maps of same size
    
    # ========================================================================
    # LAYER 2: First Max Pooling Layer
    # ========================================================================
    # Max Pooling reduces spatial dimensions by taking max value in each region
    # pool_size=(2, 2): Takes max over 2×2 regions
    # This reduces height and width by factor of 2
    
    model.add(
        layers.MaxPooling2D(
            pool_size=(2, 2),
            name="MaxPool1"
        )
    )
    # Output shape: (14, 14, 32) - dimensions reduced by half
    
    # ========================================================================
    # LAYER 3: Second Convolutional Layer
    # ========================================================================
    # This layer processes the 32 feature maps from previous layer
    # 64 filters to learn more complex patterns
    
    model.add(
        layers.Conv2D(
            filters=64,
            kernel_size=(3, 3),
            activation="relu",
            padding="same",
            name="Conv2"
        )
    )
    # Output shape: (14, 14, 64) - now 64 feature maps
    
    # ========================================================================
    # LAYER 4: Second Max Pooling Layer
    # ========================================================================
    # Further reduce spatial dimensions
    
    model.add(
        layers.MaxPooling2D(
            pool_size=(2, 2),
            name="MaxPool2"
        )
    )
    # Output shape: (7, 7, 64)
    
    # ========================================================================
    # LAYER 5: Flatten Layer
    # ========================================================================
    # Convert 3D feature maps (7, 7, 64) to 1D vector (3136,)
    # This prepares data for fully connected layers
    # Flattening: 7 × 7 × 64 = 3,136 neurons
    
    model.add(
        layers.Flatten(
            name="Flatten"
        )
    )
    # Output shape: (3136,)
    
    # ========================================================================
    # LAYER 6: Dropout Layer
    # ========================================================================
    # Dropout randomly deactivates neurons during training
    # rate=0.5: 50% of neurons are randomly set to 0 during training
    # Benefits:
    # - Prevents overfitting by forcing network to learn redundant features
    # - Acts as an ensemble of networks
    # - Only active during training (not during prediction)
    
    model.add(
        layers.Dropout(
            rate=0.5,
            name="Dropout1"
        )
    )
    
    # ========================================================================
    # LAYER 7: First Dense (Fully Connected) Layer
    # ========================================================================
    # Dense layer with 128 neurons
    # Learns complex decision boundaries for classification
    
    model.add(
        layers.Dense(
            units=128,
            activation="relu",
            name="Dense1"
        )
    )
    # Output shape: (128,)
    
    # ========================================================================
    # LAYER 8: Second Dropout Layer
    # ========================================================================
    # Another dropout layer for additional regularization
    
    model.add(
        layers.Dropout(
            rate=0.5,
            name="Dropout2"
        )
    )
    
    # ========================================================================
    # LAYER 9: Output (Dense) Layer
    # ========================================================================
    # Dense layer with 10 neurons (one for each digit class)
    # Softmax activation: Converts outputs to probability distribution
    # - Ensures all outputs sum to 1
    # - Each output represents probability of that class
    
    model.add(
        layers.Dense(
            units=10,
            activation="softmax",
            name="Output"
        )
    )
    # Output shape: (10,) - probabilities for each digit class
    
    # Print model architecture
    print("\nModel Architecture:")
    model.summary()
    
    return model


# ============================================================================
# SECTION 4: MODEL COMPILATION
# ============================================================================

def compile_model(model):
    """
    Compile the model with optimizer, loss function, and metrics.
    
    Parameters:
        model: Keras model to compile
    """
    
    print("\n" + "=" * 70)
    print("STEP 3: COMPILING MODEL")
    print("=" * 70)
    
    # ========================================================================
    # OPTIMIZER: Adam (Adaptive Moment Estimation)
    # ========================================================================
    # - Maintains learning rate for each parameter individually
    # - Adapts learning rates during training
    # - Generally converges faster than standard SGD
    # - learning_rate=0.001: Initial learning rate (can be tuned)
    
    optimizer = keras.optimizers.Adam(learning_rate=0.001)
    
    # ========================================================================
    # LOSS FUNCTION: Categorical Crossentropy
    # ========================================================================
    # Measures difference between predicted and true probability distributions
    # Formula: loss = -Σ(true_label × log(predicted_probability))
    # - Used for multi-class classification
    # - Requires one-hot encoded labels
    # - Penalizes confident wrong predictions more heavily
    
    loss_function = "categorical_crossentropy"
    
    # ========================================================================
    # METRICS: Accuracy
    # ========================================================================
    # Percentage of correct predictions during training/evaluation
    # Not used for optimization, only for monitoring performance
    
    metrics = ["accuracy"]
    
    # Compile the model with specified optimizer, loss, and metrics
    model.compile(
        optimizer=optimizer,
        loss=loss_function,
        metrics=metrics
    )
    
    print("Model compiled successfully!")
    print(f"Optimizer: {optimizer.__class__.__name__}")
    print(f"Loss Function: {loss_function}")
    print(f"Metrics: {metrics}")
    
    return model


# ============================================================================
# SECTION 5: MODEL TRAINING
# ============================================================================

def train_model(model, x_train, y_train, epochs=15, batch_size=128):
    """
    Train the CNN model on MNIST training data.
    
    Parameters:
        model: Compiled Keras model
        x_train: Training images
        y_train: Training labels (one-hot encoded)
        epochs: Number of passes over training data
        batch_size: Number of samples per gradient update
        
    Returns:
        history: Training history object containing metrics per epoch
    """
    
    print("\n" + "=" * 70)
    print("STEP 4: TRAINING MODEL")
    print("=" * 70)
    
    # ========================================================================
    # TRAINING CONFIGURATION
    # ========================================================================
    # batch_size: Number of samples to process before updating weights
    # - Smaller batch size: More frequent updates, noisier gradients
    # - Larger batch size: Faster processing, smoother gradients
    # - 128 is a good default for most problems
    
    # validation_split: Fraction of training data to use for validation
    # - 0.1 means 10% of training data is used for validation
    # - Validation data is not used for training, only for monitoring
    # - Helps detect overfitting
    
    # verbose: Logging level
    # - 0: Silent
    # - 1: Progress bar
    # - 2: One line per epoch
    
    history = model.fit(
        x=x_train,                    # Training images
        y=y_train,                    # Training labels
        batch_size=batch_size,        # Samples per update
        epochs=epochs,                # Number of passes over dataset
        validation_split=0.1,         # Use 10% for validation
        verbose=1,                    # Show progress bar
        shuffle=True                  # Shuffle data each epoch (better learning)
    )
    
    # ========================================================================
    # WHAT HAPPENS DURING TRAINING
    # ========================================================================
    # For each epoch:
    # 1. Shuffle training data randomly
    # 2. Split into batches of 128 samples
    # 3. For each batch:
    #    - Forward pass: Make predictions
    #    - Calculate loss
    #    - Backward pass: Calculate gradients
    #    - Update weights using optimizer
    # 4. After each epoch, evaluate on validation set
    # 5. Display metrics: loss, accuracy, val_loss, val_accuracy
    
    return history


# ============================================================================
# SECTION 6: MODEL EVALUATION
# ============================================================================

def evaluate_model(model, x_test, y_test):
    """
    Evaluate trained model on test data.
    
    Parameters:
        model: Trained Keras model
        x_test: Test images
        y_test: Test labels (one-hot encoded)
        
    Returns:
        test_loss: Loss value on test data
        test_accuracy: Accuracy percentage on test data
    """
    
    print("\n" + "=" * 70)
    print("STEP 5: EVALUATING MODEL")
    print("=" * 70)
    
    # ========================================================================
    # TEST SET EVALUATION
    # ========================================================================
    # Evaluate model on completely unseen test data
    # This gives unbiased estimate of model performance
    # verbose=0: No output during evaluation
    
    test_loss, test_accuracy = model.evaluate(
        x_test,           # Test images
        y_test,           # Test labels
        verbose=0         # Silent mode
    )
    
    # Print evaluation results
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {test_accuracy:.4f} ({test_accuracy*100:.2f}%)")
    
    return test_loss, test_accuracy


# ============================================================================
# SECTION 7: MAKING PREDICTIONS
# ============================================================================

def make_predictions(model, x_test, y_test, num_samples=10):
    """
    Make predictions on test samples and display results.
    
    Parameters:
        model: Trained Keras model
        x_test: Test images
        y_test: Test labels (one-hot encoded)
        num_samples: Number of samples to predict on
    """
    
    print("\n" + "=" * 70)
    print("STEP 6: MAKING PREDICTIONS")
    print("=" * 70)
    
    # ========================================================================
    # PREDICT ON SUBSET OF TEST DATA
    # ========================================================================
    # model.predict() returns probability distribution for each class
    # Output shape: (num_samples, 10) - probability for each digit
    
    predictions = model.predict(x_test[:num_samples], verbose=0)
    
    print(f"\nPredictions on first {num_samples} test samples:\n")
    print(f"{'Sample':<8} {'Predicted':<12} {'True':<8} {'Confidence':<12} {'Correct':<8}")
    print("-" * 50)
    
    correct_count = 0
    
    # Iterate through samples
    for i in range(num_samples):
        # Get predicted class: class with highest probability
        predicted_class = np.argmax(predictions[i])
        
        # Get true class: convert one-hot to class index
        true_class = np.argmax(y_test[i])
        
        # Get confidence: maximum probability value
        confidence = np.max(predictions[i])
        
        # Check if prediction is correct
        is_correct = predicted_class == true_class
        correct_count += is_correct
        
        # Print results
        print(
            f"{i:<8} {predicted_class:<12} {true_class:<8} "
            f"{confidence:<12.4f} {str(is_correct):<8}"
        )
    
    # Print accuracy on this subset
    subset_accuracy = correct_count / num_samples * 100
    print(f"\nAccuracy on {num_samples} samples: {subset_accuracy:.2f}%")
    
    return predictions


# ============================================================================
# SECTION 8: VISUALIZATION
# ============================================================================

def visualize_training_history(history):
    """
    Plot training and validation metrics over epochs.
    
    Parameters:
        history: Training history object from model.fit()
    """
    
    print("\n" + "=" * 70)
    print("STEP 7: VISUALIZING TRAINING HISTORY")
    print("=" * 70)
    
    # Create figure with subplots for loss and accuracy
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
    
    # ========================================================================
    # PLOT 1: Loss (Training vs Validation)
    # ========================================================================
    # Shows how model error changes over epochs
    # - Training loss should generally decrease
    # - If validation loss increases while training loss decreases: overfitting
    
    ax1.plot(history.history["loss"], label="Training Loss", marker="o")
    ax1.plot(history.history["val_loss"], label="Validation Loss", marker="s")
    ax1.set_title("Model Loss Over Epochs", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Loss (Categorical Crossentropy)")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # ========================================================================
    # PLOT 2: Accuracy (Training vs Validation)
    # ========================================================================
    # Shows how model accuracy changes over epochs
    # - Both should generally increase
    # - Gap between training and validation accuracy indicates overfitting
    
    ax2.plot(history.history["accuracy"], label="Training Accuracy", marker="o")
    ax2.plot(history.history["val_accuracy"], label="Validation Accuracy", marker="s")
    ax2.set_title("Model Accuracy Over Epochs", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Accuracy")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    # Adjust layout and display
    plt.tight_layout()
    plt.savefig("training_history.png", dpi=100, bbox_inches="tight")
    print("\nTraining history plot saved as 'training_history.png'")
    plt.show()


def visualize_predictions(x_test, y_test, predictions, num_samples=10):
    """
    Display sample images with predictions.
    
    Parameters:
        x_test: Test images
        y_test: Test labels (one-hot encoded)
        predictions: Model predictions
        num_samples: Number of samples to display
    """
    
    print("\nVisualizing sample predictions...")
    
    # Create figure with subplots
    fig, axes = plt.subplots(2, 5, figsize=(12, 5))
    axes = axes.flatten()
    
    # Display up to 10 samples
    num_to_display = min(num_samples, 10)
    
    for i in range(num_to_display):
        # Get image and squeeze to remove channel dimension for display
        image = x_test[i].squeeze()
        
        # Get predicted and true classes
        predicted = np.argmax(predictions[i])
        true = np.argmax(y_test[i])
        confidence = np.max(predictions[i])
        
        # Determine color: green if correct, red if incorrect
        color = "green" if predicted == true else "red"
        
        # Display image
        axes[i].imshow(image, cmap="gray")
        axes[i].set_title(
            f"Pred: {predicted}\nTrue: {true}\nConf: {confidence:.2f}",
            color=color,
            fontweight="bold"
        )
        axes[i].axis("off")
    
    plt.tight_layout()
    plt.savefig("predictions_visualization.png", dpi=100, bbox_inches="tight")
    print("Predictions visualization saved as 'predictions_visualization.png'")
    plt.show()


# ============================================================================
# SECTION 9: MAIN EXECUTION
# ============================================================================

def main():
    """
    Main function to run the entire CNN pipeline.
    """
    
    print("\n" + "=" * 70)
    print("CNN BASICS: COMPLETE TUTORIAL")
    print("MNIST Handwritten Digit Classification")
    print("=" * 70)
    
    # ========================================================================
    # Step 1: Load and preprocess data
    # ========================================================================
    x_train, y_train, x_test, y_test = load_and_preprocess_data()
    
    # ========================================================================
    # Step 2: Build CNN model
    # ========================================================================
    model = build_cnn_model()
    
    # ========================================================================
    # Step 3: Compile model
    # ========================================================================
    model = compile_model(model)
    
    # ========================================================================
    # Step 4: Train model
    # ========================================================================
    history = train_model(
        model,
        x_train,
        y_train,
        epochs=15,      # Number of training passes
        batch_size=128  # Samples per update
    )
    
    # ========================================================================
    # Step 5: Evaluate on test data
    # ========================================================================
    test_loss, test_accuracy = evaluate_model(model, x_test, y_test)
    
    # ========================================================================
    # Step 6: Make predictions
    # ========================================================================
    predictions = make_predictions(model, x_test, y_test, num_samples=10)
    
    # ========================================================================
    # Step 7: Visualize training history
    # ========================================================================
    visualize_training_history(history)
    
    # ========================================================================
    # Step 8: Visualize predictions
    # ========================================================================
    visualize_predictions(x_test, y_test, predictions, num_samples=10)
    
    # ========================================================================
    # Save model
    # ========================================================================
    print("\n" + "=" * 70)
    print("SAVING MODEL")
    print("=" * 70)
    
    # Save trained model for future use
    model.save("mnist_cnn_model.keras")
    print("Model saved as 'mnist_cnn_model.keras'")
    
    print("\n" + "=" * 70)
    print("TUTORIAL COMPLETE!")
    print("=" * 70)
    print(f"\nFinal Test Accuracy: {test_accuracy*100:.2f}%")
    print("\nNext steps:")
    print("1. Try different model architectures")
    print("2. Experiment with hyperparameters")
    print("3. Apply to other datasets (CIFAR-10, Fashion-MNIST)")
    print("4. Implement data augmentation")
    print("5. Try transfer learning with pre-trained models")


# ============================================================================
# EXECUTE MAIN FUNCTION
# ============================================================================

if __name__ == "__main__":
    main()
