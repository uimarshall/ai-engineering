# Quick Reference Guide: Keras vs PyTorch

## Installation

### Keras

```bash
pip install tensorflow
```

### PyTorch

```bash
pip install torch torchvision torchaudio
```

---

## Basic Model Structure

### Keras

```python
from tensorflow import keras
from tensorflow.keras import layers

model = keras.Sequential([
    layers.Dense(64, activation='relu', input_shape=(20,)),
    layers.Dense(32, activation='relu'),
    layers.Dense(1, activation='sigmoid')
])

model.compile(loss='binary_crossentropy', optimizer='adam', metrics=['accuracy'])
model.fit(X_train, y_train, epochs=10, batch_size=32)
```

### PyTorch

```python
import torch.nn as nn
import torch.optim as optim

class MyModel(nn.Module):
    def __init__(self):
        super(MyModel, self).__init__()
        self.fc1 = nn.Linear(20, 64)
        self.fc2 = nn.Linear(64, 32)
        self.fc3 = nn.Linear(32, 1)
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        x = self.sigmoid(self.fc3(x))
        return x

model = MyModel()
criterion = nn.BCELoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

# Manual training loop
for epoch in range(10):
    outputs = model(X_train)
    loss = criterion(outputs, y_train)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

---

## Common Activation Functions

| Framework | Activation             | Usage                      |
| --------- | ---------------------- | -------------------------- |
| Keras     | `activation='relu'`    | Hidden layers              |
| Keras     | `activation='sigmoid'` | Binary classification      |
| Keras     | `activation='softmax'` | Multi-class classification |
| PyTorch   | `nn.ReLU()`            | Hidden layers              |
| PyTorch   | `nn.Sigmoid()`         | Binary classification      |
| PyTorch   | Softmax in loss        | Multi-class classification |

---

## Loss Functions

| Problem               | Keras                             | PyTorch                 |
| --------------------- | --------------------------------- | ----------------------- |
| Binary Classification | `loss='binary_crossentropy'`      | `nn.BCELoss()`          |
| Multi-class           | `loss='categorical_crossentropy'` | `nn.CrossEntropyLoss()` |
| Regression            | `loss='mse'`                      | `nn.MSELoss()`          |

---

## Optimizers

| Optimizer | Keras                 | PyTorch                             |
| --------- | --------------------- | ----------------------------------- |
| Adam      | `optimizer='adam'`    | `optim.Adam(model.parameters())`    |
| SGD       | `optimizer='sgd'`     | `optim.SGD(model.parameters())`     |
| RMSprop   | `optimizer='rmsprop'` | `optim.RMSprop(model.parameters())` |

---

## Training Process

### Keras (Automatic)

```python
# 1. Define model
model = keras.Sequential([...])

# 2. Compile
model.compile(loss=..., optimizer=..., metrics=...)

# 3. Train (automatic training loop)
model.fit(X_train, y_train, epochs=10, batch_size=32)

# 4. Evaluate
model.evaluate(X_test, y_test)

# 5. Predict
predictions = model.predict(X_test)
```

### PyTorch (Manual)

```python
# 1. Define model
model = MyModel()

# 2. Define loss and optimizer
criterion = nn.SomeL_oss()
optimizer = optim.SomeOptimizer(model.parameters())

# 3. Manual training loop
for epoch in range(epochs):
    model.train()  # Set to training mode
    for X_batch, y_batch in dataloader:
        # Forward pass
        outputs = model(X_batch)
        loss = criterion(outputs, y_batch)

        # Backward pass
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

# 4. Evaluate
model.eval()
with torch.no_grad():
    outputs = model(X_test)
    loss = criterion(outputs, y_test)

# 5. Predict
predictions = model(X_test)
```

---

## Key Differences Summary

| Aspect               | Keras                        | PyTorch                        |
| -------------------- | ---------------------------- | ------------------------------ |
| **API Level**        | High-level, declarative      | Low-level, imperative          |
| **Code Length**      | Concise                      | More verbose                   |
| **Debugging**        | Harder                       | Easier (Python debugger works) |
| **Flexibility**      | Less flexible                | Highly flexible                |
| **Learning Curve**   | Easier                       | Steeper                        |
| **Training Loop**    | Automatic (model.fit)        | Manual (write loop)            |
| **Model Definition** | Sequential or Functional API | Class inheriting nn.Module     |
| **Best For**         | Beginners, rapid prototyping | Research, custom architectures |

---

## Common Gotchas

### Keras

- Always remember to compile before training
- Input shape specified in first layer only
- Use sparse_categorical_crossentropy for integer labels

### PyTorch

- Remember to call optimizer.zero_grad() before backward pass
- Use model.train() and model.eval() appropriately
- Target shape must match output shape (may need unsqueeze/squeeze)
- Use torch.no_grad() for inference to save memory
- PyTorch uses dim/dims parameter instead of axis

---

## Resources

- **Keras Docs**: https://keras.io/
- **PyTorch Docs**: https://pytorch.org/
- **Deep Learning Book**: http://www.deeplearningbook.org/
- **Fast.ai**: https://www.fast.ai/

---

## Need Help?

- **Keras**: Better for beginners, simpler API
- **PyTorch**: Better for research, more control
- Start with Keras, learn PyTorch later for advanced projects
- Both frameworks use the same mathematical concepts underneath
