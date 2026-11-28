# Introduction to Keras: Deep Learning for Humans

## What is Keras?

Keras is a high-level deep learning framework that sits on top of TensorFlow. It was originally created by Google engineer François Chollet and is designed to be intuitive and user-friendly for building deep learning models with minimal code.

> **Keras Motto:** "Deep learning for humans, not for machines"

Keras makes it easy to build neural networks by providing pre-built components and abstractions that allow data scientists and programmers to quickly create deep learning models without having to write everything from scratch.

### Why Use Keras?

- **User-Friendly:** Intuitive API that's easy to learn
- **Well-Documented:** Extensive documentation and many code examples on [keras.io](https://keras.io)
- **Popular:** Most commonly used framework alongside TensorFlow and PyTorch
- **Integrated:** Keras is now integrated into TensorFlow (v2.0+)

**Image Placeholder:** _Comparison of deep learning frameworks_

## Popular Deep Learning Frameworks

The three most commonly used open-source frameworks are:

1. **TensorFlow & Keras** - Now integrated together (Keras runs on top of TensorFlow)
2. **PyTorch** - Popular in research communities
3. **Other frameworks** - Various specialized options

> **Note:** Each framework has pros and cons depending on your task, but for most use cases, the choice comes down to personal preference and familiarity.

**Image Placeholder:** _Framework logos and features comparison_

## Building Neural Networks in Keras: Two Approaches

Keras provides two main ways to build neural networks:

1. **Sequential Approach** - Simple, layer-by-layer stacking
2. **Functional Approach** - More flexible, allows complex architectures

---

## 1. Sequential Approach

The Sequential approach is the most straightforward way to build neural networks. You stack layers on top of each other in order.

### How It Works

1. Create a Sequential model object
2. Add layers one by one using `model.add()`
3. Configure the model with `model.compile()`
4. Train with `model.fit()`

### Code Example

```python
from tensorflow import keras
from tensorflow.keras import layers

# Step 1: Create a Sequential model
model = keras.Sequential()

# Step 2: Add layers sequentially
model.add(layers.Dense(units=64, activation='relu', input_shape=(input_dim,)))
model.add(layers.Dense(units=32, activation='relu'))
model.add(layers.Dense(units=1, activation='sigmoid'))

# Step 3: Compile the model
model.compile(
    loss='binary_crossentropy',  # For binary classification
    optimizer='adam',             # Optimization algorithm
    metrics=['accuracy']          # Metrics to track
)

# Step 4: Train the model
model.fit(
    x=training_data,
    y=training_labels,
    validation_data=(validation_data, validation_labels),
    epochs=10,
    batch_size=32
)
```

### Key Parameters Explained

| Parameter    | Purpose                                   | Beginner Tips                                                                                   |
| ------------ | ----------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `units`      | Number of neurons in the layer            | Start with 32-128 for hidden layers                                                             |
| `activation` | Activation function (relu, sigmoid, etc.) | Use `relu` for hidden layers, `sigmoid` for binary output, `softmax` for multi-class            |
| `loss`       | Loss function                             | Use `binary_crossentropy` for binary classification, `categorical_crossentropy` for multi-class |
| `optimizer`  | Gradient descent algorithm                | `adam` is a great default choice                                                                |
| `metrics`    | What to track during training             | `accuracy` is common for classification problems                                                |
| `epochs`     | Number of passes through the data         | Try 10-50 to start                                                                              |

**Image Placeholder:** _Sequential model architecture diagram showing layers stacked vertically_

---

## 2. Functional Approach

The Functional approach is more flexible and allows you to build more complex network architectures, including models with multiple inputs or outputs.

### When to Use Functional API

- **Multiple Inputs:** Different data types entering at different points
- **Multiple Outputs:** Different prediction tasks simultaneously
- **Complex Connections:** Layers that skip connections or branch off

### Code Example: Multiple Outputs

```python
from tensorflow import keras
from tensorflow.keras import layers

# Step 1: Define the input layer
input_layer = layers.Input(shape=(input_dim,), name='input')

# Step 2: Add first hidden layer
layer_one = layers.Dense(64, activation='relu', name='hidden_1')(input_layer)

# Step 3: Add second hidden layer
layer_two = layers.Dense(32, activation='relu', name='hidden_2')(layer_one)

# Step 4: Create multiple output branches
output_1 = layers.Dense(1, activation='sigmoid', name='binary_output')(layer_one)
output_2 = layers.Dense(5, activation='softmax', name='multiclass_output')(layer_two)

# Step 5: Create the model by specifying inputs and outputs
model = keras.Model(
    inputs=input_layer,
    outputs=[output_1, output_2],  # Multiple outputs as a list
    name='multi_output_model'
)

# Step 6: Compile the model
model.compile(
    loss=['binary_crossentropy', 'categorical_crossentropy'],
    optimizer='adam',
    metrics=['accuracy']
)
```

### Sequential vs. Functional: Side-by-Side Comparison

**Sequential Approach:**

```python
model = keras.Sequential()
model.add(layers.Dense(64, activation='relu'))
model.add(layers.Dense(32, activation='relu'))
model.add(layers.Dense(1, activation='sigmoid'))
```

**Functional Approach:**

```python
inputs = layers.Input(shape=(input_dim,))
x = layers.Dense(64, activation='relu')(inputs)
x = layers.Dense(32, activation='relu')(x)
outputs = layers.Dense(1, activation='sigmoid')(x)
model = keras.Model(inputs=inputs, outputs=outputs)
```

**Image Placeholder:** _Functional model architecture showing multiple inputs/outputs and complex connections_

---

## Model Configuration

Once you've built your model (sequential or functional), you need to configure it before training.

### Compile Parameters

```python
model.compile(
    optimizer='adam',                           # How to update weights
    loss='binary_crossentropy',                # What to minimize
    metrics=['accuracy']                        # What to track
)
```

### Common Loss Functions

| Task                       | Loss Function              |
| -------------------------- | -------------------------- |
| Binary Classification      | `binary_crossentropy`      |
| Multi-class Classification | `categorical_crossentropy` |
| Regression                 | `mean_squared_error`       |

### Common Optimizers

| Optimizer | Use Case                                   |
| --------- | ------------------------------------------ |
| `adam`    | General purpose, works well for most tasks |
| `sgd`     | Classic stochastic gradient descent        |
| `rmsprop` | Good for RNNs                              |

---

## Training Your Model

```python
history = model.fit(
    x=X_train,
    y=y_train,
    validation_data=(X_val, y_val),
    epochs=10,
    batch_size=32,
    verbose=1  # 0 = silent, 1 = progress bar, 2 = one line per epoch
)
```

### Training Parameters

- **`epochs`:** How many times to loop through the entire dataset
- **`batch_size`:** How many samples to process before updating weights (default: 32)
- **`validation_data`:** Separate data to evaluate during training (not used for learning)
- **`verbose`:** How much output to show during training

**Image Placeholder:** _Training curve showing loss and accuracy over epochs_

---

## Making Predictions

```python
# Single prediction
prediction = model.predict(new_data)

# Batch predictions
predictions = model.predict(batch_of_data)
```

---

## Why Two Approaches Exist

- **Sequential:** Simpler for most standard tasks, easier to learn, less code
- **Functional:** More powerful for complex architectures, multiple inputs/outputs, non-linear connections

---

## Key Takeaways

✅ Keras provides an intuitive, human-friendly API for deep learning  
✅ Use **Sequential** for simple, stacked architectures  
✅ Use **Functional** for complex models with multiple inputs/outputs  
✅ Always `compile()` before training  
✅ Use `fit()` to train and `predict()` to make predictions  
✅ Check the [Keras documentation](https://keras.io) for detailed examples and parameters

---

## Next Steps

Now that you understand Keras fundamentals, you're ready to:

1. Write Python code to build your first neural network
2. Train models on real data
3. Visualize results and analyze performance
4. Experiment with different architectures and hyperparameters

This is an exciting journey into deep learning! 🚀
