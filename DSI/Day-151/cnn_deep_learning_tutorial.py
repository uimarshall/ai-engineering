"""
Convolutional Neural Networks (CNN) - Deep Learning Tutorial

This tutorial demonstrates how to build, train, and use Convolutional Neural Networks (CNNs)
for image classification tasks. CNNs are specially designed for processing data that has a 
grid-like structure (images, videos, etc.).

Key Concepts Covered:
- What are CNNs and why they're better for images
- Convolutional layers (feature extraction)
- Pooling layers (dimensionality reduction)
- Fully connected layers (classification)
- Complete model architecture
- Training and evaluation
- Making predictions on new images
- Visualization of results
"""

# ============================================================================
# IMPORT NECESSARY LIBRARIES
# ============================================================================

# Deep Learning Framework (TensorFlow/Keras for neural networks)
import tensorflow as tf  # Main deep learning library
from tensorflow import keras  # High-level API for building models
from tensorflow.keras import layers  # Layer components for building networks
from tensorflow.keras.models import Sequential  # Model type for stacking layers
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout  # Specific layers
from tensorflow.keras.datasets import mnist  # Pre-loaded MNIST dataset (handwritten digits)
from tensorflow.keras.utils import to_categorical  # One-hot encoding for labels
from tensorflow.keras.optimizers import Adam  # Optimization algorithm

# Data manipulation and visualization
import numpy as np  # Numerical operations
import matplotlib.pyplot as plt  # Plotting and visualization
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score  # Evaluation metrics

# Suppress warnings for cleaner output
import warnings
warnings.filterwarnings('ignore')


# ============================================================================
# CLASS: CONVOLUTIONAL NEURAL NETWORK (CNN) BUILDER
# ============================================================================

class ConvolutionalNeuralNetwork:
    """
    A class to build, train, and use Convolutional Neural Networks (CNNs).
    
    CNNs are designed specifically for image processing because they:
    1. Use convolution operations to extract spatial features
    2. Reduce data dimensions with pooling
    3. Learn hierarchical feature representations
    4. Require fewer parameters than fully connected networks
    5. Are translation-invariant (recognize patterns regardless of position)
    
    Attributes:
    -----------
    model : keras.Sequential
        The compiled CNN model ready for training
    history : dict
        Training history including loss and accuracy metrics
    is_trained : bool
        Flag indicating if model has been trained
    """
    
    def __init__(self, input_shape=(28, 28, 1), num_classes=10):
        """
        Initialize the CNN model with specified architecture.
        
        Parameters:
        -----------
        input_shape : tuple
            Shape of input images (height, width, channels)
            For MNIST: (28, 28, 1) = 28x28 grayscale images
            For color images: (height, width, 3) = RGB channels
            
        num_classes : int
            Number of output classes for classification
            For MNIST digits: 10 classes (0-9)
        """
        
        # Store configuration parameters
        self.input_shape = input_shape  # Store input dimensions
        self.num_classes = num_classes  # Store number of classes
        self.model = None  # Will be initialized later
        self.history = None  # Will store training history
        self.is_trained = False  # Flag for model training status
        
        # Build the neural network architecture
        self._build_model()
        
        print("[OK] CNN Model initialized successfully!")
    
    
    def _build_model(self):
        """
        Build the Convolutional Neural Network architecture.
        
        Architecture Overview:
        1. INPUT LAYER: Receives 28x28x1 images
        2. CONV BLOCK 1: 32 filters (3x3 kernel) > Extract basic features
        3. POOL LAYER 1: Max pooling (2x2) > Reduce dimensions
        4. CONV BLOCK 2: 64 filters (3x3 kernel) > Extract complex features
        5. POOL LAYER 2: Max pooling (2x2) > Further dimensionality reduction
        6. FLATTEN LAYER: Convert 2D feature maps to 1D vector
        7. DENSE LAYER 1: 128 neurons > Learn non-linear relationships
        8. DROPOUT: Randomly disable 50% of neurons > Prevent overfitting
        9. OUTPUT LAYER: 10 neurons (softmax) > Predict class probabilities
        
        Why this architecture?
        - Early convolution layers learn simple features (edges, corners)
        - Later convolution layers learn complex features (shapes, objects)
        - Pooling reduces computation and helps focus on important features
        - Dense layers combine features for final classification
        """
        
        # Create a Sequential model (stack layers one after another)
        self.model = Sequential([
            
            # ================================================================
            # CONVOLUTIONAL BLOCK 1: Extract basic features from raw pixels
            # ================================================================
            
            # First Convolutional Layer
            # Input: 28x28x1 image
            # Filters: 32 (number of feature detectors)
            # Kernel size: (3,3) (each filter looks at 3x3 pixel windows)
            # Activation: ReLU (Rectified Linear Unit) = max(0, x)
            # Output: 26x26x32 (dimensions reduce because of valid padding)
            Conv2D(
                filters=32,  # Number of filters (feature maps)
                kernel_size=(3, 3),  # Filter size (3x3 pixel windows)
                activation='relu',  # Activation function (introduces non-linearity)
                input_shape=self.input_shape,  # First layer must specify input shape
                padding='same',  # 'same' padding keeps dimensions, 'valid' reduces them
                name='conv_layer_1'  # Descriptive layer name
            ),
            
            # ================================================================
            # POOLING LAYER 1: Reduce spatial dimensions
            # ================================================================
            
            # Max Pooling Layer
            # Takes maximum value from 2x2 windows
            # Reduces 26x26 > 13x13 (50% reduction in each dimension)
            # Benefits: Faster computation, focus on important features, reduce overfitting
            MaxPooling2D(
                pool_size=(2, 2),  # Window size for pooling
                strides=(2, 2),  # Step size (non-overlapping windows)
                name='pool_layer_1'
            ),
            
            # ================================================================
            # CONVOLUTIONAL BLOCK 2: Extract more complex features
            # ================================================================
            
            # Second Convolutional Layer
            # Input: 13x13x32 (output from previous pooling)
            # Filters: 64 (more filters for more complex feature extraction)
            # Output: 11x11x64
            Conv2D(
                filters=64,  # More filters for capturing more complex patterns
                kernel_size=(3, 3),
                activation='relu',  # Same activation function
                padding='same',
                name='conv_layer_2'
            ),
            
            # ================================================================
            # POOLING LAYER 2: Further reduce dimensions
            # ================================================================
            
            MaxPooling2D(
                pool_size=(2, 2),
                strides=(2, 2),
                name='pool_layer_2'
            ),
            
            # ================================================================
            # FLATTENING LAYER: Convert 2D feature maps to 1D vector
            # ================================================================
            
            # Flatten converts 2D feature maps to 1D vector for dense layers
            # Input: 2D feature maps
            # Output: 1D vector of all features concatenated
            # Example: 5x5x64 feature maps > 1600 dimensional vector
            Flatten(name='flatten_layer'),
            
            # ================================================================
            # DENSE LAYER (FULLY CONNECTED): Learn non-linear combinations
            # ================================================================
            
            # First Dense Layer with 128 neurons
            # Learns complex combinations of extracted features
            # ReLU activation introduces non-linearity
            Dense(
                units=128,  # Number of neurons in this layer
                activation='relu',  # Activation function
                name='dense_layer_1'
            ),
            
            # ================================================================
            # DROPOUT LAYER: Prevent overfitting
            # ================================================================
            
            # Dropout randomly disables 50% of neurons during training
            # This forces the network to learn redundant representations
            # Prevents co-adaptation (neurons relying too much on each other)
            # During testing (prediction), all neurons are used
            Dropout(
                rate=0.5,  # Dropout rate: 50% of neurons randomly disabled
                name='dropout_layer'
            ),
            
            # ================================================================
            # OUTPUT LAYER: Classification predictions
            # ================================================================
            
            # Final Dense Layer with 10 neurons (one for each class: 0-9)
            # Softmax activation converts outputs to probability distribution
            # Sum of probabilities = 1
            Dense(
                units=self.num_classes,  # 10 classes for MNIST digits
                activation='softmax',  # Softmax for multi-class classification
                name='output_layer'
            )
        ])
        
        # Print model architecture summary
        print("\n[>] CNN Architecture Created:")
        print("=" * 70)
        self.model.summary()
        print("=" * 70)
    
    
    def compile_model(self, learning_rate=0.001):
        """
        Compile the model with optimizer, loss function, and metrics.
        
        Compilation specifies how the model will learn:
        1. OPTIMIZER: Algorithm for updating weights (Adam, SGD, RMSprop, etc.)
        2. LOSS FUNCTION: Measure of prediction error
        3. METRICS: Performance indicators to monitor
        
        Parameters:
        -----------
        learning_rate : float
            Step size for weight updates (default: 0.001)
            Smaller values: Slower but more stable learning
            Larger values: Faster but risk missing optimal weights
        """
        
        # Create optimizer with specified learning rate
        optimizer = Adam(learning_rate=learning_rate)
        
        # Compile the model
        self.model.compile(
            optimizer=optimizer,  # Adam optimizer (adaptive learning rates)
            loss='categorical_crossentropy',  # For multi-class classification
            metrics=['accuracy']  # Track accuracy during training
        )
        
        print("[OK] Model compiled successfully!")
        print(f"   Optimizer: Adam (learning_rate={learning_rate})")
        print(f"   Loss: Categorical Crossentropy")
        print(f"   Metrics: Accuracy")
    
    
    def train(self, X_train, y_train, X_val=None, y_val=None, epochs=10, batch_size=128):
        """
        Train the CNN model on training data.
        
        Training Process:
        1. Forward pass: Input > Network > Predictions
        2. Loss calculation: Compare predictions to actual labels
        3. Backward pass: Calculate gradients via backpropagation
        4. Weight updates: Adjust weights to minimize loss
        5. Repeat for all batches in epoch
        
        Parameters:
        -----------
        X_train : np.ndarray
            Training images (shape: n_samples x height x width x channels)
        y_train : np.ndarray
            Training labels (shape: n_samples x num_classes, one-hot encoded)
        X_val : np.ndarray, optional
            Validation images for monitoring during training
        y_val : np.ndarray, optional
            Validation labels
        epochs : int
            Number of complete passes through the training data
            More epochs = longer training but potentially better accuracy
        batch_size : int
            Number of samples processed before weight update
            Smaller batch sizes: More frequent updates but noisier gradients
            Larger batch sizes: Smoother gradients but fewer updates per epoch
        """
        
        print("\n" + "=" * 70)
        print("CNN MODEL TRAINING PHASE")
        print("=" * 70)
        
        print(f"\n[>] Training Configuration:")
        print(f"   Epochs: {epochs}")
        print(f"   Batch Size: {batch_size}")
        print(f"   Training Samples: {len(X_train)}")
        if X_val is not None:
            print(f"   Validation Samples: {len(X_val)}")
        
        print(f"\n[>] Starting Training...")
        
        # Train the model
        self.history = self.model.fit(
            X_train, y_train,  # Training data and labels
            epochs=epochs,  # Number of training epochs
            batch_size=batch_size,  # Samples per batch
            validation_data=(X_val, y_val) if X_val is not None else None,  # Validation set
            verbose=1  # Print progress
        )
        
        # Mark model as trained
        self.is_trained = True
        
        print("\n[OK] Training completed!")
    
    
    def evaluate(self, X_test, y_test):
        """
        Evaluate the trained model on test data.
        
        Parameters:
        -----------
        X_test : np.ndarray
            Test images
        y_test : np.ndarray
            Test labels (one-hot encoded)
            
        Returns:
        --------
        dict : Contains test loss and accuracy
        """
        
        if not self.is_trained:
            raise ValueError("Model must be trained before evaluation!")
        
        print("\n" + "=" * 70)
        print("CNN MODEL EVALUATION")
        print("=" * 70)
        
        # Evaluate on test set
        test_loss, test_accuracy = self.model.evaluate(X_test, y_test, verbose=0)
        
        print(f"\n[>] Test Results:")
        print(f"   Test Loss: {test_loss:.4f}")
        print(f"   Test Accuracy: {test_accuracy*100:.2f}%")
        
        # Make predictions on test set
        y_pred_prob = self.model.predict(X_test, verbose=0)  # Probabilities
        y_pred = np.argmax(y_pred_prob, axis=1)  # Class predictions (0-9)
        y_test_labels = np.argmax(y_test, axis=1)  # True class labels
        
        # Calculate detailed metrics
        print(f"\n[>] Detailed Classification Report:")
        print(classification_report(y_test_labels, y_pred, 
                                   target_names=[str(i) for i in range(10)]))
        
        # Confusion matrix
        conf_matrix = confusion_matrix(y_test_labels, y_pred)
        
        return {
            'loss': test_loss,
            'accuracy': test_accuracy,
            'predictions': y_pred,
            'probabilities': y_pred_prob,
            'confusion_matrix': conf_matrix
        }
    
    
    def predict(self, X_new):
        """
        Make predictions on new images.
        
        Parameters:
        -----------
        X_new : np.ndarray
            New images to predict on (can be single image or batch)
            
        Returns:
        --------
        dict : Contains predictions and confidence scores
        """
        
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions!")
        
        # Handle single image input
        if len(X_new.shape) == 3:  # Single image
            X_new = np.expand_dims(X_new, axis=0)
        
        # Get predictions
        predictions_prob = self.model.predict(X_new, verbose=0)
        predictions_class = np.argmax(predictions_prob, axis=1)
        confidence = np.max(predictions_prob, axis=1)
        
        # Format results
        results = []
        for i, (pred_class, pred_prob, conf) in enumerate(zip(predictions_class, predictions_prob, confidence)):
            results.append({
                'predicted_digit': int(pred_class),
                'confidence': float(conf),
                'all_probabilities': {
                    digit: float(prob)
                    for digit, prob in enumerate(pred_prob)
                }
            })
        
        # Return single result if input was single image
        return results[0] if len(results) == 1 else results
    
    
    def visualize_predictions(self, X_images, true_labels=None, num_samples=10):
        """
        Visualize sample predictions.
        
        Parameters:
        -----------
        X_images : np.ndarray
            Images to visualize
        true_labels : np.ndarray, optional
            True labels for comparison
        num_samples : int
            Number of samples to display
        """
        
        # Limit number of samples
        num_samples = min(num_samples, len(X_images))
        
        # Create figure with subplots
        fig, axes = plt.subplots(2, 5, figsize=(15, 6))
        axes = axes.flatten()
        
        # Get predictions
        predictions = self.predict(X_images[:num_samples])
        
        for idx in range(num_samples):
            # Get image and prediction
            image = X_images[idx].squeeze()  # Remove channel dimension for grayscale
            pred_result = predictions if isinstance(predictions, dict) else predictions[idx]
            pred_digit = pred_result['predicted_digit']
            confidence = pred_result['confidence']
            
            # Plot
            axes[idx].imshow(image, cmap='gray')
            
            # Title with prediction and true label
            if true_labels is not None:
                true_label = np.argmax(true_labels[idx])
                color = 'green' if pred_digit == true_label else 'red'
                axes[idx].set_title(f'Pred: {pred_digit}, True: {true_label}\nConf: {confidence:.2f}', 
                                   color=color, fontweight='bold')
            else:
                axes[idx].set_title(f'Predicted: {pred_digit}\nConfidence: {confidence:.2f}')
            
            axes[idx].axis('off')
        
        plt.tight_layout()
        plt.savefig('cnn_predictions.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("[OK] Prediction visualization saved as 'cnn_predictions.png'")
    
    
    def plot_training_history(self):
        """
        Plot training and validation metrics over epochs.
        """
        
        if self.history is None:
            print("No training history available!")
            return
        
        # Create subplots for loss and accuracy
        fig, axes = plt.subplots(1, 2, figsize=(14, 4))
        
        # Plot loss
        axes[0].plot(self.history.history['loss'], label='Training Loss', marker='o')
        if 'val_loss' in self.history.history:
            axes[0].plot(self.history.history['val_loss'], label='Validation Loss', marker='s')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Loss')
        axes[0].set_title('Model Loss Over Epochs')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Plot accuracy
        axes[1].plot(self.history.history['accuracy'], label='Training Accuracy', marker='o')
        if 'val_accuracy' in self.history.history:
            axes[1].plot(self.history.history['val_accuracy'], label='Validation Accuracy', marker='s')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Accuracy')
        axes[1].set_title('Model Accuracy Over Epochs')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('training_history.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("[OK] Training history saved as 'training_history.png'")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def load_and_preprocess_data():
    """
    Load MNIST dataset and preprocess for CNN.
    
    MNIST: 70,000 handwritten digit images (28x28 pixels)
    - 60,000 training images
    - 10,000 test images
    - Labels: 0-9 (10 classes)
    
    Returns:
    --------
    tuple : (X_train, y_train, X_test, y_test)
    """
    
    print("\n[>] Loading MNIST Dataset...")
    
    # Load MNIST dataset from Keras
    (X_train, y_train), (X_test, y_test) = mnist.load_data()
    
    print(f"   Training samples: {len(X_train)}")
    print(f"   Test samples: {len(X_test)}")
    print(f"   Image shape: {X_train.shape[1:]}")
    
    # ================================================================
    # PREPROCESSING STEPS
    # ================================================================
    
    # Step 1: Normalize pixel values to 0-1 range
    # Original values: 0-255 (uint8)
    # Normalized values: 0-1 (float32)
    # Why? Helps network converge faster and prevents numerical issues
    X_train = X_train.astype('float32') / 255.0
    X_test = X_test.astype('float32') / 255.0
    
    # Step 2: Add channel dimension for CNN
    # Images are 28x28 (grayscale)
    # Need to reshape to 28x28x1 (height, width, channels)
    X_train = np.expand_dims(X_train, axis=-1)
    X_test = np.expand_dims(X_test, axis=-1)
    
    # Step 3: One-hot encode labels
    # Original: [0, 1, 2, ..., 9] (integer labels)
    # One-hot: [[1,0,0,...], [0,1,0,...], ...] (binary matrix)
    # Why? Required for categorical crossentropy loss function
    y_train = to_categorical(y_train, 10)
    y_test = to_categorical(y_test, 10)
    
    # Step 4: Split training data into train and validation sets
    # Training: 90% of data (54,000 samples)
    # Validation: 10% of data (6,000 samples)
    split_idx = int(0.9 * len(X_train))
    X_train_set = X_train[:split_idx]
    y_train_set = y_train[:split_idx]
    X_val_set = X_train[split_idx:]
    y_val_set = y_train[split_idx:]
    
    print(f"   Training set: {len(X_train_set)}")
    print(f"   Validation set: {len(X_val_set)}")
    print(f"   Preprocessed image shape: {X_train_set.shape[1:]}")
    print("[OK] Data loaded and preprocessed!")
    
    return X_train_set, y_train_set, X_val_set, y_val_set, X_test, y_test


def visualize_sample_images(X_data, y_data, num_samples=10):
    """
    Visualize sample images from dataset.
    
    Parameters:
    -----------
    X_data : np.ndarray
        Image data
    y_data : np.ndarray
        Label data (one-hot encoded)
    num_samples : int
        Number of samples to display
    """
    
    fig, axes = plt.subplots(2, 5, figsize=(12, 5))
    axes = axes.flatten()
    
    for idx in range(num_samples):
        # Get image and label
        image = X_data[idx].squeeze()
        label = np.argmax(y_data[idx])
        
        # Plot
        axes[idx].imshow(image, cmap='gray')
        axes[idx].set_title(f'Digit: {label}', fontsize=12, fontweight='bold')
        axes[idx].axis('off')
    
    plt.tight_layout()
    plt.savefig('sample_mnist_images.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("[OK] Sample images visualization saved as 'sample_mnist_images.png'")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """
    Main function to run complete CNN tutorial.
    """
    
    print("\n" + "=" * 70)
    print("CONVOLUTIONAL NEURAL NETWORKS - DEEP LEARNING TUTORIAL")
    print("=" * 70)
    
    # Step 1: Load and preprocess data
    print("\n[STEP 1] Loading and Preprocessing Data")
    print("-" * 70)
    X_train, y_train, X_val, y_val, X_test, y_test = load_and_preprocess_data()
    
    # Step 2: Visualize sample images
    print("\n[STEP 2] Visualizing Sample Images")
    print("-" * 70)
    visualize_sample_images(X_train, y_train, num_samples=10)
    
    # Step 3: Create and compile CNN model
    print("\n[STEP 3] Building CNN Model")
    print("-" * 70)
    cnn = ConvolutionalNeuralNetwork(input_shape=(28, 28, 1), num_classes=10)
    cnn.compile_model(learning_rate=0.001)
    
    # Step 4: Train the model
    print("\n[STEP 4] Training the Model")
    print("-" * 70)
    cnn.train(
        X_train, y_train,
        X_val=X_val, y_val=y_val,
        epochs=10,  # Number of complete passes through data
        batch_size=128  # Samples per gradient update
    )
    
    # Step 5: Plot training history
    print("\n[STEP 5] Analyzing Training History")
    print("-" * 70)
    cnn.plot_training_history()
    
    # Step 6: Evaluate on test set
    print("\n[STEP 6] Evaluating Model on Test Data")
    print("-" * 70)
    eval_results = cnn.evaluate(X_test, y_test)
    
    # Step 7: Visualize predictions
    print("\n[STEP 7] Visualizing Sample Predictions")
    print("-" * 70)
    cnn.visualize_predictions(X_test, y_test, num_samples=10)
    
    # Step 8: Make predictions on new samples
    print("\n[STEP 8] Making Predictions on New Samples")
    print("-" * 70)
    sample_indices = [0, 10, 25, 50]
    for idx in sample_indices:
        result = cnn.predict(X_test[idx])
        print(f"   Image {idx}: Predicted {result['predicted_digit']} "
              f"(Confidence: {result['confidence']*100:.2f}%)")
    
    # Print final summary
    print("\n" + "=" * 70)
    print("CNN TUTORIAL COMPLETE!")
    print("=" * 70)
    print(f"\nFinal Test Accuracy: {eval_results['accuracy']*100:.2f}%")
    print(f"Final Test Loss: {eval_results['loss']:.4f}")
    print("\nKey Takeaways:")
    print("OK CNNs use convolutional layers to extract spatial features")
    print("OK Pooling layers reduce dimensions and computation")
    print("OK Flattening converts 2D feature maps to 1D vectors")
    print("OK Dense layers perform final classification")
    print("OK Dropout prevents overfitting by regularizing the model")
    print("OK Proper data preprocessing is crucial for model performance")
    print("=" * 70)


# Run the tutorial
if __name__ == "__main__":
    main()

