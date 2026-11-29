"""
PyTorch Neural Networks Tutorial - Practical Examples
This file contains working examples for binary classification, 
multi-class classification, and regression using PyTorch.
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


# ============================================================================
# EXAMPLE 1: SIMPLE BINARY CLASSIFICATION WITH PYTORCH
# ============================================================================

def example_1_binary_classification():
    """
    Example 1: Binary Classification
    Predicting whether a point belongs to class 0 or class 1
    """
    print("\n" + "="*70)
    print("EXAMPLE 1: BINARY CLASSIFICATION WITH PYTORCH")
    print("="*70)
    
    # Set random seed for reproducibility
    torch.manual_seed(42)
    np.random.seed(42)
    
    # Step 1: Create synthetic data
    # Generate 100 random samples with 20 features each
    X_train = torch.randn(100, 20)
    # Generate random binary labels (0 or 1) and convert to float
    y_train = torch.randint(0, 2, (100,)).float()
    
    print(f"Training data shape: {X_train.shape}")  # torch.Size([100, 20])
    print(f"Training labels shape: {y_train.shape}")  # torch.Size([100])
    
    # Step 2: Define model class
    # Every PyTorch model must inherit from nn.Module
    class BinaryClassifier(nn.Module):
        def __init__(self):
            # Call parent class constructor
            super(BinaryClassifier, self).__init__()
            
            # Define layers as instance variables
            # Linear layer: input 20, output 64 neurons
            self.fc1 = nn.Linear(20, 64)
            # Linear layer: input 64, output 32 neurons
            self.fc2 = nn.Linear(64, 32)
            # Output layer: input 32, output 1 (binary classification)
            self.fc3 = nn.Linear(32, 1)
            
            # Activation functions
            self.relu = nn.ReLU()
            self.sigmoid = nn.Sigmoid()
        
        def forward(self, x):
            """
            Forward pass through the network
            Define how data flows through layers
            """
            # First layer: apply linear transformation, then ReLU activation
            x = self.relu(self.fc1(x))
            # Second layer: apply linear transformation, then ReLU activation
            x = self.relu(self.fc2(x))
            # Output layer: apply linear transformation, then Sigmoid activation
            # Sigmoid ensures output is between 0 and 1
            x = self.sigmoid(self.fc3(x))
            return x
    
    # Step 3: Instantiate the model
    model = BinaryClassifier()
    print("\nModel Architecture:")
    print(model)
    
    # Step 4: Define loss function and optimizer
    # BCELoss (Binary Cross Entropy) is used for binary classification
    criterion = nn.BCELoss()
    # Adam optimizer adaptively adjusts learning rates for each parameter
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print(f"\nLoss Function: BCELoss")
    print(f"Optimizer: Adam (learning rate: 0.001)")
    
    # Step 5: Training loop
    # Manually implement the training process
    epochs = 10
    batch_size = 32
    
    for epoch in range(epochs):
        # Shuffle data
        indices = torch.randperm(len(X_train))
        X_shuffled = X_train[indices]
        y_shuffled = y_train[indices]
        
        epoch_loss = 0
        
        # Mini-batch training
        for i in range(0, len(X_train), batch_size):
            # Get mini-batch
            X_batch = X_shuffled[i:i+batch_size]
            y_batch = y_shuffled[i:i+batch_size]
            
            # Forward pass: compute predictions
            outputs = model(X_batch)
            # Compute loss (squeeze to remove extra dimension)
            loss = criterion(outputs, y_batch.unsqueeze(1))
            
            # Backward pass
            # Set gradients to zero (important!)
            optimizer.zero_grad()
            # Compute gradients using backpropagation
            loss.backward()
            # Update weights using computed gradients
            optimizer.step()
            
            epoch_loss += loss.item()
        
        # Print progress every 2 epochs
        if (epoch + 1) % 2 == 0:
            avg_loss = epoch_loss / (len(X_train) // batch_size)
            print(f"Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.4f}")
    
    # Step 6: Make predictions
    # Set model to evaluation mode (disables dropout, etc.)
    model.eval()
    # Disable gradient computation for inference
    with torch.no_grad():
        predictions = model(X_train[:5])
    
    print("\nPredictions for first 5 samples:")
    for i, pred in enumerate(predictions):
        # Convert to Python float
        pred_value = pred.item()
        # Round to get binary prediction
        binary_pred = "Class 1" if pred_value > 0.5 else "Class 0"
        print(f"Sample {i+1}: {pred_value:.4f} -> {binary_pred}")
    
    # Step 7: Evaluate on training data
    model.eval()
    with torch.no_grad():
        train_outputs = model(X_train)
        train_loss = criterion(train_outputs, y_train.unsqueeze(1))
        # Convert predictions to binary and calculate accuracy
        train_predictions = (train_outputs > 0.5).float().squeeze()
        accuracy = (train_predictions == y_train).float().mean()
    
    print(f"\nTrain Loss: {train_loss.item():.4f}")
    print(f"Train Accuracy: {accuracy.item():.2%}")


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
    
    # Set random seeds
    torch.manual_seed(42)
    np.random.seed(42)
    
    # Step 1: Load and prepare data
    iris = load_iris()
    X = iris.data  # 150 samples, 4 features
    y = iris.target  # 150 labels (0, 1, or 2)
    
    print(f"Dataset shape: {X.shape}")
    print(f"Number of classes: {len(np.unique(y))}")
    print(f"Class labels: {iris.target_names}")
    
    # Step 2: Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Step 3: Normalize features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)
    
    # Convert to PyTorch tensors
    # FloatTensor for features, LongTensor for class labels
    X_train = torch.FloatTensor(X_train)
    y_train = torch.LongTensor(y_train)
    X_test = torch.FloatTensor(X_test)
    y_test = torch.LongTensor(y_test)
    
    print(f"Train set size: {X_train.shape[0]}")
    print(f"Test set size: {X_test.shape[0]}")
    
    # Step 4: Create DataLoader
    # DataLoader handles batching and shuffling automatically
    train_dataset = TensorDataset(X_train, y_train)
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    
    # Step 5: Define multi-class classifier
    class MultiClassifier(nn.Module):
        def __init__(self):
            super(MultiClassifier, self).__init__()
            # Input: 4 features
            self.fc1 = nn.Linear(4, 64)
            # Hidden layer: 64 neurons
            self.fc2 = nn.Linear(64, 32)
            # Output layer: 3 neurons (one per class)
            self.fc3 = nn.Linear(32, 3)
            # Activation and regularization
            self.relu = nn.ReLU()
            # Dropout randomly disables neurons to prevent overfitting
            # p=0.2 means 20% of neurons are disabled
            self.dropout = nn.Dropout(0.2)
        
        def forward(self, x):
            # First layer with ReLU activation
            x = self.relu(self.fc1(x))
            # Apply dropout during training
            x = self.dropout(x)
            # Second layer with ReLU activation
            x = self.relu(self.fc2(x))
            # Output layer (no activation - CrossEntropyLoss expects raw scores)
            x = self.fc3(x)
            return x
    
    # Step 6: Instantiate model
    model = MultiClassifier()
    print("\nModel Architecture:")
    print(model)
    
    # Step 7: Define loss and optimizer
    # CrossEntropyLoss for multi-class classification
    # It combines LogSoftmax and NLLLoss for numerical stability
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print(f"\nLoss Function: CrossEntropyLoss")
    print(f"Optimizer: Adam (learning rate: 0.001)")
    
    # Step 8: Training loop
    epochs = 20
    
    for epoch in range(epochs):
        # Set model to training mode (enables dropout, etc.)
        model.train()
        epoch_loss = 0
        
        # Iterate through DataLoader
        for X_batch, y_batch in train_loader:
            # Forward pass
            outputs = model(X_batch)
            # Compute loss
            loss = criterion(outputs, y_batch)
            
            # Backward pass
            optimizer.zero_grad()  # Clear old gradients
            loss.backward()  # Compute gradients
            optimizer.step()  # Update weights
            
            epoch_loss += loss.item()
        
        # Print progress every 5 epochs
        if (epoch + 1) % 5 == 0:
            avg_loss = epoch_loss / len(train_loader)
            print(f"Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.4f}")
    
    # Step 9: Evaluate on test set
    model.eval()  # Set to evaluation mode
    with torch.no_grad():
        # Forward pass on entire test set
        test_outputs = model(X_test)
        # Get predicted class (argmax)
        test_predictions = torch.argmax(test_outputs, dim=1)
        # Calculate accuracy
        correct = (test_predictions == y_test).float().sum()
        accuracy = correct / len(y_test)
    
    test_loss = criterion(test_outputs, y_test).item()
    print(f"\nTest Loss: {test_loss:.4f}")
    print(f"Test Accuracy: {accuracy.item():.2%}")
    
    # Step 10: Make predictions on first 5 test samples
    with torch.no_grad():
        predictions = model(X_test[:5])
        predicted_classes = torch.argmax(predictions, dim=1)
    
    print("\nPredictions vs Actual for first 5 test samples:")
    for i in range(5):
        pred_class = predicted_classes[i].item()
        actual_class = y_test[i].item()
        pred_name = iris.target_names[pred_class]
        actual_name = iris.target_names[actual_class]
        # Get confidence (softmax of max output)
        confidence = torch.softmax(predictions[i], dim=0)[pred_class].item()
        print(f"Predicted: {pred_name} (confidence: {confidence:.2%}) | Actual: {actual_name}")


# ============================================================================
# EXAMPLE 3: REGRESSION WITH PYTORCH
# ============================================================================

def example_3_regression():
    """
    Example 3: Regression
    Predict continuous values (house prices, temperature, etc.)
    """
    print("\n" + "="*70)
    print("EXAMPLE 3: REGRESSION WITH PYTORCH")
    print("="*70)
    
    # Set random seed
    torch.manual_seed(42)
    np.random.seed(42)
    
    # Step 1: Create synthetic regression data
    # 100 training samples with 10 features
    X_train = torch.randn(100, 10)
    # Target: linear combination of features plus noise
    y_train = (3 * X_train.sum(dim=1)) + torch.randn(100) * 0.5
    
    # 20 test samples
    X_test = torch.randn(20, 10)
    y_test = (3 * X_test.sum(dim=1)) + torch.randn(20) * 0.5
    
    print(f"Training data shape: {X_train.shape}")
    print(f"Target values range: [{y_train.min():.2f}, {y_train.max():.2f}]")
    
    # Step 2: Define regression model
    class RegressionNet(nn.Module):
        def __init__(self):
            super(RegressionNet, self).__init__()
            # Input: 10 features
            self.fc1 = nn.Linear(10, 64)
            # Hidden: 64 neurons
            self.fc2 = nn.Linear(64, 32)
            # Output: 1 continuous value
            self.fc3 = nn.Linear(32, 1)
            self.relu = nn.ReLU()
            self.dropout = nn.Dropout(0.2)
        
        def forward(self, x):
            x = self.relu(self.fc1(x))
            x = self.dropout(x)
            x = self.relu(self.fc2(x))
            # No activation on output layer for regression
            # This allows any real-valued output
            x = self.fc3(x)
            return x
    
    # Step 3: Instantiate model
    model = RegressionNet()
    print("\nModel Architecture:")
    print(model)
    
    # Step 4: Define loss and optimizer
    # MSELoss (Mean Squared Error) is standard for regression
    criterion = nn.MSELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print(f"\nLoss Function: MSELoss")
    print(f"Optimizer: Adam (learning rate: 0.001)")
    
    # Step 5: Training loop
    epochs = 20
    batch_size = 16
    
    for epoch in range(epochs):
        model.train()
        epoch_loss = 0
        
        # Mini-batch training
        for i in range(0, len(X_train), batch_size):
            # Get batch
            X_batch = X_train[i:i+batch_size]
            y_batch = y_train[i:i+batch_size]
            
            # Forward pass
            outputs = model(X_batch)
            # Squeeze to match target shape
            loss = criterion(outputs.squeeze(), y_batch)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            epoch_loss += loss.item()
        
        # Print progress every 5 epochs
        if (epoch + 1) % 5 == 0:
            avg_loss = epoch_loss / (len(X_train) // batch_size)
            print(f"Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.4f}")
    
    # Step 6: Evaluate on test set
    model.eval()
    with torch.no_grad():
        test_outputs = model(X_test)
        test_loss = criterion(test_outputs.squeeze(), y_test)
        # Calculate Mean Absolute Error for interpretability
        mae = torch.abs(test_outputs.squeeze() - y_test).mean()
    
    print(f"\nTest Loss (MSE): {test_loss.item():.4f}")
    print(f"Test MAE: {mae.item():.4f}")
    
    # Step 7: Make predictions
    with torch.no_grad():
        y_pred = model(X_test[:5])
    
    print("\nPredictions vs Actual for first 5 test samples:")
    for i in range(5):
        pred = y_pred[i].item()
        actual = y_test[i].item()
        error = abs(pred - actual)
        print(f"Predicted: {pred:.2f} | Actual: {actual:.2f} | Error: {error:.2f}")


# ============================================================================
# EXAMPLE 4: CUSTOM TRAINING WITH VALIDATION
# ============================================================================

def example_4_custom_training_with_validation():
    """
    Example 4: Custom Training with Validation
    Shows best practices: training, validation, early stopping
    """
    print("\n" + "="*70)
    print("EXAMPLE 4: CUSTOM TRAINING WITH VALIDATION")
    print("="*70)
    
    torch.manual_seed(42)
    np.random.seed(42)
    
    # Step 1: Create data with train/val split
    X = torch.randn(200, 15)
    y = torch.randint(0, 2, (200,)).float()
    
    # Split into train and validation
    split = int(0.8 * len(X))
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]
    
    print(f"Training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    
    # Step 2: Define simple model
    class SimpleClassifier(nn.Module):
        def __init__(self):
            super(SimpleClassifier, self).__init__()
            self.fc1 = nn.Linear(15, 32)
            self.fc2 = nn.Linear(32, 16)
            self.fc3 = nn.Linear(16, 1)
            self.relu = nn.ReLU()
            self.sigmoid = nn.Sigmoid()
        
        def forward(self, x):
            x = self.relu(self.fc1(x))
            x = self.relu(self.fc2(x))
            x = self.sigmoid(self.fc3(x))
            return x
    
    model = SimpleClassifier()
    criterion = nn.BCELoss()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    
    # Step 3: Training loop with validation
    epochs = 15
    train_losses = []
    val_losses = []
    best_val_loss = float('inf')
    patience = 5
    patience_counter = 0
    
    for epoch in range(epochs):
        # Training phase
        model.train()
        train_outputs = model(X_train)
        train_loss = criterion(train_outputs, y_train.unsqueeze(1))
        
        optimizer.zero_grad()
        train_loss.backward()
        optimizer.step()
        
        # Validation phase
        model.eval()
        with torch.no_grad():
            val_outputs = model(X_val)
            val_loss = criterion(val_outputs, y_val.unsqueeze(1))
        
        train_losses.append(train_loss.item())
        val_losses.append(val_loss.item())
        
        # Early stopping check
        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            # Save best model
            best_model_state = model.state_dict().copy()
        else:
            patience_counter += 1
        
        if (epoch + 1) % 3 == 0:
            print(f"Epoch {epoch+1}/{epochs} | Train Loss: {train_loss.item():.4f} | Val Loss: {val_loss.item():.4f}")
        
        # Early stopping
        if patience_counter >= patience:
            print(f"Early stopping at epoch {epoch+1}")
            model.load_state_dict(best_model_state)
            break
    
    # Step 4: Plot training history
    plot_training_history(train_losses, val_losses, "Custom Training with Validation")
    
    print(f"\nBest validation loss: {best_val_loss.item():.4f}")


# ============================================================================
# HELPER FUNCTION: PLOT TRAINING HISTORY
# ============================================================================

def plot_training_history(train_losses, val_losses, title):
    """
    Helper function to visualize training progress
    
    Parameters:
    train_losses: List of training losses
    val_losses: List of validation losses
    title: Title for the plot
    """
    plt.figure(figsize=(10, 5))
    
    # Plot losses
    plt.plot(train_losses, label='Train Loss', marker='o')
    plt.plot(val_losses, label='Validation Loss', marker='s')
    
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title(title)
    plt.legend()
    plt.grid(True)
    
    # Uncomment to save: plt.savefig(f'{title.replace(" ", "_")}_training.png')
    # plt.show()
    plt.close()


# ============================================================================
# MAIN: RUN ALL EXAMPLES
# ============================================================================

if __name__ == "__main__":
    print("\n" + "#"*70)
    print("PYTORCH NEURAL NETWORKS TUTORIAL - ALL EXAMPLES")
    print("#"*70)
    
    # Run all examples
    example_1_binary_classification()
    example_2_multiclass_classification()
    example_3_regression()
    example_4_custom_training_with_validation()
    
    print("\n" + "#"*70)
    print("ALL EXAMPLES COMPLETED!")
    print("#"*70)
    print("\nKey Takeaways:")
    print("1. All models inherit from nn.Module")
    print("2. Define layers in __init__, logic in forward()")
    print("3. Use criterion for loss, optimizer for updates")
    print("4. Manual training loop gives you control")
    print("5. Use model.train() and model.eval() appropriately")
    print("6. Use torch.no_grad() to disable gradients for inference")
