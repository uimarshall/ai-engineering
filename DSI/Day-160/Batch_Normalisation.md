# Batch Normalisation

## Why normalise inputs?

![House price, age and size rescaled from different ranges to values between zero and one before entering a neural network](image.png)

The image shows **min-max scaling** of three input features. For example, house ages of 4, 43 and 12 become approximately 0, 1 and 0.21. Bringing features onto comparable scales can make optimisation easier and help gradient descent converge faster.

- Min-max scaling maps values relative to a minimum and maximum; **standardisation** instead typically subtracts the mean and divides by the standard deviation.
- Split the data first. Fit input-scaling statistics on the training set, then reuse them for validation, test and future inputs to avoid data leakage.
- Input preprocessing is still useful with batch normalisation: it acts before the network, whereas batch normalisation acts on intermediate values inside it.

## Batch normalisation inside a network

![CNN diagram showing batch normalisation between the convolutional layer and activation function](image-1.png)

As training updates the weights, the distribution and scale of intermediate activations can change. **Batch normalisation** (batch norm) normalises a layer's values using statistics from the current mini-batch during training. This can improve optimisation and allow faster or more stable training, although the benefit depends on the model and task.

For each feature or channel, batch norm computes:

1. **Mini-batch statistics:** mean $\mu_B$ and variance $\sigma_B^2$
2. **Normalisation:** $\hat{x} = \frac{x - \mu_B}{\sqrt{\sigma_B^2 + \epsilon}}$, where $\epsilon$ prevents division by zero
3. **Scale and shift:** $y = \gamma\hat{x} + \beta$, where $\gamma$ (scale) and $\beta$ (offset) are learnable parameters

The learned scale and offset let the network choose a useful output distribution; batch norm does not force its final outputs to remain between 0 and 1. In a typical CNN, statistics are computed per channel across the batch and spatial positions. For a dense layer, they are typically computed per feature across the batch.

The diagram places batch norm **after convolution and before activation**. It can also be placed after the activation; the best arrangement depends on the architecture and should be validated rather than assumed. Batch norm can also be used with dense layers in artificial neural networks.

### Training and inference

- **Training:** use the current mini-batch statistics and update moving averages of the mean and variance.
- **Inference:** use the stored moving averages rather than statistics from the current input batch.
- Very small or unrepresentative batches can produce noisy statistics. Alternatives such as layer or group normalisation may work better in those cases.

## Keras example

![Keras code placing BatchNormalization between a convolutional layer and ReLU, followed by max pooling](image-2.png)

The image shows a convolution with 64 filters, followed by batch normalisation, ReLU and pooling. An equivalent example with its imports is:

```python
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Activation, BatchNormalization, Conv2D, MaxPooling2D

model = Sequential([
    Conv2D(64, (3, 3)),
    BatchNormalization(),
    Activation("relu"),
    MaxPooling2D((2, 2)),
])
```

The convolution has no activation argument, so its outputs reach batch norm before ReLU. Add an input shape and further layers appropriate for the task when building a complete model.

## Key takeaways

- Scale input features appropriately, using statistics fitted on training data.
- Batch norm operates within the network and learns an additional scale and offset.
- Training and inference use different statistics; batch norm is not a replacement for input preprocessing.
- Layer placement and batch size matter, and improved training speed or accuracy is not guaranteed.
