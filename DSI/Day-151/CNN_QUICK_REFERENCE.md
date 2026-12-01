# CNN Quick Reference Guide

## ⚡ 30-Second Overview

**What:** Convolutional Neural Networks for image classification
**Why:** Automatically learn features from images
**How:** Convolution → Pooling → Dense → Softmax

---

## 🏗️ Basic Architecture Template

```python
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout

# Simple CNN
model = Sequential([
    Conv2D(32, 3, activation='relu', input_shape=(28, 28, 1)),  # Convolution
    MaxPooling2D(2),                                              # Pooling
    Conv2D(64, 3, activation='relu'),                             # Convolution
    MaxPooling2D(2),                                              # Pooling
    Flatten(),                                                    # Flatten
    Dense(128, activation='relu'),                                # Fully connected
    Dropout(0.5),                                                 # Regularization
    Dense(10, activation='softmax')                               # Output
])

# Compile
model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])

# Train
model.fit(X_train, y_train, epochs=10, batch_size=128, validation_split=0.1)

# Evaluate
model.evaluate(X_test, y_test)

# Predict
model.predict(X_new)
```

---

## 🔧 Hyperparameter Tuning Guide

### Learning Rate

```python
# Too high (diverges)
optimizer = Adam(learning_rate=0.1)

# Too low (slow)
optimizer = Adam(learning_rate=0.00001)

# Just right (default)
optimizer = Adam(learning_rate=0.001)
```

### Batch Size

```python
# Small (noisy but frequent updates)
model.fit(..., batch_size=32)

# Medium (balanced)
model.fit(..., batch_size=128)

# Large (smooth but fewer updates)
model.fit(..., batch_size=512)
```

### Number of Filters

```python
# Small (underfitting)
Conv2D(16, 3)

# Medium (good balance)
Conv2D(32, 3)
Conv2D(64, 3)

# Large (overfitting risk)
Conv2D(256, 3)
```

### Kernel Size

```python
# Small (fine details)
Conv2D(filters, (3, 3))

# Large (big features)
Conv2D(filters, (5, 5))

# Very large (expensive)
Conv2D(filters, (7, 7))
```

### Dropout Rate

```python
# No dropout (overfitting risk)
# Dropout(0.0)

# Light (minimal regularization)
Dropout(0.2)

# Medium (good for most cases)
Dropout(0.5)

# Heavy (underfitting risk)
Dropout(0.8)
```

### Epochs

```python
# Too few (underfitting)
model.fit(..., epochs=1)

# Right amount
model.fit(..., epochs=10)

# Too many (overfitting)
model.fit(..., epochs=100)
```

---

## 🎯 Data Preprocessing Checklist

```python
import numpy as np
from tensorflow.keras.utils import to_categorical

# 1. NORMALIZE (0-255 → 0-1)
X_train = X_train / 255.0
X_test = X_test / 255.0

# 2. ADD CHANNEL DIMENSION (H×W → H×W×1)
X_train = np.expand_dims(X_train, -1)
X_test = np.expand_dims(X_test, -1)

# 3. ONE-HOT ENCODE LABELS (integer → binary matrix)
y_train = to_categorical(y_train, num_classes=10)
y_test = to_categorical(y_test, num_classes=10)

# 4. SPLIT TRAIN/VALIDATION
split = int(0.9 * len(X_train))
X_val = X_train[split:]
y_val = y_train[split:]
X_train = X_train[:split]
y_train = y_train[:split]

# 5. VERIFY SHAPES
print(X_train.shape)  # (N, H, W, C)
print(y_train.shape)  # (N, num_classes)
```

---

## 📊 Common Architectures

### LeNet (Simple, for small images)

```python
Sequential([
    Conv2D(6, 5, activation='relu', input_shape=(28, 28, 1)),
    MaxPooling2D(2),
    Conv2D(16, 5, activation='relu'),
    MaxPooling2D(2),
    Flatten(),
    Dense(120, activation='relu'),
    Dense(84, activation='relu'),
    Dense(10, activation='softmax')
])
```

### Medium CNN

```python
Sequential([
    Conv2D(32, 3, activation='relu', input_shape=(32, 32, 3), padding='same'),
    MaxPooling2D(2),
    Conv2D(64, 3, activation='relu', padding='same'),
    MaxPooling2D(2),
    Conv2D(128, 3, activation='relu', padding='same'),
    MaxPooling2D(2),
    Flatten(),
    Dense(256, activation='relu'),
    Dropout(0.5),
    Dense(10, activation='softmax')
])
```

### Deep CNN

```python
Sequential([
    # Block 1
    Conv2D(64, 3, activation='relu', input_shape=(224, 224, 3), padding='same'),
    Conv2D(64, 3, activation='relu', padding='same'),
    MaxPooling2D(2),

    # Block 2
    Conv2D(128, 3, activation='relu', padding='same'),
    Conv2D(128, 3, activation='relu', padding='same'),
    MaxPooling2D(2),

    # Block 3
    Conv2D(256, 3, activation='relu', padding='same'),
    Conv2D(256, 3, activation='relu', padding='same'),
    MaxPooling2D(2),

    # Classification
    Flatten(),
    Dense(1024, activation='relu'),
    Dropout(0.5),
    Dense(1024, activation='relu'),
    Dropout(0.5),
    Dense(10, activation='softmax')
])
```

---

## 🚨 Quick Diagnosis

### Underfitting (Training Acc < 70%)

```python
# More layers
Conv2D(32, 3) → Conv2D(32, 3) → Conv2D(64, 3)

# Bigger network
Dense(128) → Dense(256)

# More epochs
epochs=10 → epochs=50

# Reduce dropout
Dropout(0.5) → Dropout(0.2)

# Increase learning rate
learning_rate=0.001 → learning_rate=0.01
```

### Overfitting (Train Acc >> Test Acc)

```python
# Add dropout
Dense(128)
Dropout(0.5)  # Add this

# Reduce model size
Dense(256) → Dense(128)

# Add regularization
Dense(128, kernel_regularizer='l2')

# More dropout
Dropout(0.2) → Dropout(0.5)

# Early stopping
callback = EarlyStopping(monitor='val_loss', patience=5)
model.fit(..., callbacks=[callback])

# Reduce data augmentation
# (if using it)
```

### Training Very Slow

```python
# Use GPU
import tensorflow as tf
print(tf.config.list_physical_devices('GPU'))

# Bigger batch size
batch_size=32 → batch_size=256

# Smaller model
Remove layers
Reduce filters (64 → 32)

# Reduce data size
X_train = X_train[:10000]  # For testing
```

### Loss goes NaN

```python
# Reduce learning rate
learning_rate=0.001 → learning_rate=0.0001

# Normalize data
X_train = X_train / 255.0

# Check for bad data
assert not np.isnan(X_train).any()
assert not np.isinf(X_train).any()

# Gradient clipping
optimizer = Adam(learning_rate=0.001, clipvalue=1.0)
```

---

## 📈 Layer Dimension Calculator

```
For Conv2D:
output_size = (input_size - kernel_size + 2*padding) / stride + 1

Examples:
Input: 28×28, Kernel: 3×3, Padding: 'same', Stride: 1
Output: 28×28

Input: 28×28, Kernel: 3×3, Padding: 'valid', Stride: 1
Output: 26×26 (28 - 3 + 1 = 26)

For MaxPooling2D:
output_size = (input_size - pool_size) / stride + 1

Examples:
Input: 28×28, Pool: 2×2, Stride: 2
Output: 14×14 (perfect half)

Input: 28×28, Pool: 2×2, Stride: 1
Output: 27×27 (overlapping)
```

---

## 🎓 Parameter Count

```python
# Calculate parameters in a layer
Conv2D(filters=32, kernel_size=3, input_channels=3):
  Parameters = filters × (kernel_size² × input_channels + 1)
            = 32 × (3² × 3 + 1)
            = 32 × 28
            = 896

Dense(units=128, input_size=1000):
  Parameters = (input_size + 1) × units
            = (1000 + 1) × 128
            = 128,128
```

---

## 🔄 Training Loop Explained

```python
for epoch in range(epochs):
    for batch_idx, (X_batch, y_batch) in enumerate(train_data):
        # 1. FORWARD PASS
        y_pred = model(X_batch)

        # 2. CALCULATE LOSS
        loss = loss_function(y_true=y_batch, y_pred=y_pred)

        # 3. BACKWARD PASS (Backpropagation)
        gradients = compute_gradients(loss, model.weights)

        # 4. UPDATE WEIGHTS
        model.weights -= learning_rate * gradients

    # 5. EVALUATE ON VALIDATION SET
    val_loss, val_acc = model.evaluate(X_val, y_val)
    print(f"Epoch {epoch+1}: Loss={loss:.4f}, Val_Acc={val_acc:.4f}")
```

---

## 📊 Confusion Matrix Interpretation

```
Predicted:    0    1    2
Actual 0:   [ 95    3    2 ]  (95 correct, 5 wrong)
Actual 1:   [  1   98    1 ]  (98 correct, 2 wrong)
Actual 2:   [  2    4   94 ]  (94 correct, 6 wrong)

Accuracy = (95 + 98 + 94) / 300 = 95.67%

Where the model struggles:
- Confuses 0 with 1 (3 cases)
- Confuses 1 with 2 (1 case)
- Confuses 2 with 1 (4 cases)
```

---

## 🎯 Model Selection Guide

| Task                | Recommended           | Reason                       |
| ------------------- | --------------------- | ---------------------------- |
| MNIST/Fashion-MNIST | LeNet, Simple CNN     | Small 28×28 images           |
| CIFAR-10            | Medium CNN            | Small 32×32 color images     |
| ImageNet            | VGG, ResNet           | Large 224×224 images         |
| Real-time           | MobileNet, SqueezeNet | Small model for speed        |
| Medical             | Custom CNN            | Domain-specific architecture |
| Transfer Learning   | ResNet50, VGG16       | Pre-trained weights          |

---

## 💾 Save and Load Models

```python
# Save model
model.save('my_model.h5')
model.save('my_model.keras')  # Newer format

# Save only weights
model.save_weights('my_model_weights.h5')

# Save configuration
model_json = model.to_json()
with open('model_config.json', 'w') as f:
    f.write(model_json)

# Load model
from tensorflow.keras.models import load_model
loaded_model = load_model('my_model.h5')

# Load weights only
model = build_model()
model.load_weights('my_model_weights.h5')
```

---

## 🔍 Debugging Checklist

- [ ] Data shapes correct? print(X_train.shape)
- [ ] Data normalized? X_train = X_train / 255.0
- [ ] Labels one-hot encoded? y_train.shape = (N, num_classes)
- [ ] No NaN values? assert not np.isnan(X_train).any()
- [ ] Model summary reasonable? model.summary()
- [ ] Learning rate appropriate? Try 0.001
- [ ] Batch size not too large? Start with 128
- [ ] Training vs validation loss? Should be similar
- [ ] Test accuracy reasonable? Should be high
- [ ] No class imbalance? Use class_weight if needed

---

## 🚀 Performance Tips

```python
# TensorFlow/GPU optimization
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Reduce logging

# Mixed precision for faster training
from tensorflow.keras import mixed_precision
policy = mixed_precision.Policy('mixed_float16')
mixed_precision.set_global_policy(policy)

# Data pipeline optimization
train_dataset = tf.data.Dataset.from_tensor_slices((X_train, y_train))
train_dataset = train_dataset.shuffle(1000).batch(128).prefetch(tf.data.AUTOTUNE)

# Multi-GPU training
strategy = tf.distribute.MirroredStrategy()
with strategy.scope():
    model = build_model()
    model.compile(...)
```

---

## 📚 Common Loss Functions

```python
# Multi-class classification (most common)
loss='categorical_crossentropy'

# Binary classification
loss='binary_crossentropy'

# Regression
loss='mean_squared_error'
loss='mean_absolute_error'

# Custom loss
def custom_loss(y_true, y_pred):
    return tf.reduce_mean(tf.square(y_true - y_pred))
```

---

## 🎯 Activation Functions

```python
# Hidden layers (introduce non-linearity)
activation='relu'    # ReLU - most common
activation='tanh'    # Tanh - for special cases
activation='elu'     # ELU - smoother than ReLU

# Output layer
activation='softmax' # Multi-class classification
activation='sigmoid' # Binary classification
activation='linear'  # Regression
```

---

## 📊 Metrics to Track

```python
metrics=[
    'accuracy',                    # % correct predictions
    keras.metrics.Precision(),     # True positives / All positives
    keras.metrics.Recall(),        # True positives / All actual positives
    keras.metrics.AUC(),           # Area under ROC curve
]

model.compile(..., metrics=metrics)
history = model.fit(...)

# Plot
plt.plot(history.history['accuracy'])
plt.plot(history.history['val_accuracy'])
plt.show()
```

---

## 🎁 Summary Cheat Sheet

```
PREPROCESSING
├─ Normalize: X / 255.0
├─ Add channels: expand_dims(X, -1)
├─ One-hot labels: to_categorical(y, num_classes)
└─ Split: train/val/test

BUILD MODEL
├─ Conv2D (extract features)
├─ MaxPooling2D (reduce dimensions)
├─ Flatten (convert to 1D)
├─ Dense (classify)
├─ Dropout (regularize)
└─ Output layer (softmax)

COMPILE
├─ Optimizer: adam
├─ Loss: categorical_crossentropy
└─ Metrics: accuracy

TRAIN
├─ X_train, y_train
├─ epochs: 10-50
├─ batch_size: 128
└─ validation_split: 0.1

EVALUATE
├─ X_test, y_test
└─ Check if train_acc ≈ test_acc

PREDICT
├─ model.predict(X_new)
├─ np.argmax(predictions)
└─ confidence = max(predictions)
```

---

**Happy Coding! 🚀**

For detailed explanations, see **CNN_TUTORIAL.md**
For full code examples, see **cnn_deep_learning_tutorial.py**
