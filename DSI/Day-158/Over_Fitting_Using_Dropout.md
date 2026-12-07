# Reducing Overfitting with Dropout

Dropout is a regularization technique used in neural networks to help them generalize to data they have not seen during training. It randomly sets some activations to zero during training, making the network less dependent on any particular set of hidden units.

## The problem: overfitting

![A fully connected network with three inputs, two hidden layers of four neurons, and one output](image.png)

The blue nodes represent inputs, the yellow nodes represent hidden neurons, and the green node represents the output. The lines show connections with learned weights.

A network can fit the training examples so closely that it also learns noise or patterns that do not generalize. A substantially better training score than validation score can indicate overfitting. Compare appropriate training and validation metrics over time, and check for other causes of a gap, such as differences in the datasets or evaluation procedures.

## How dropout works

![A network with two hidden neurons crossed out in each layer](image-1.png)

The crossed-out neurons illustrate activations that have been set to zero for a training pass. Their outputs do not contribute to the next layer for that pass, and gradients do not flow through those dropped activations. The neurons and their weights are not permanently deleted: they can participate and be updated in later passes.

For a hidden activation `a` and dropout rate `p`, inverted dropout uses a random mask:

- With probability `p`, the activation becomes `0`.
- With probability `1 - p`, it becomes `a / (1 - p)`.

The scaling keeps the expected activation unchanged. For example, with `p = 0.5`, a retained activation of `3` becomes `6` during training. Standard Keras dropout applies this scaling automatically; do not add it yourself.

![Two versions of the same network with different hidden neurons dropped](image-2.png)

These two diagrams show different possible masks. New random masks are sampled during training, typically with independent decisions for individual activations and examples in a batch. Consequently, the diagrams are simplified illustrations, not a guarantee that every example in a batch uses the same mask.

Changing the available activations discourages the model from relying too heavily on a specific combination of neurons. It can encourage more robust representations, although it does not guarantee better performance. It is also useful to think of the masks as creating many overlapping subnetworks that share weights. This resembles an ensemble, but it is not the same as independently training and averaging a random forest.

## Training versus inference

During training, dropout is active and the random mask changes. During ordinary validation, testing, and prediction, Keras disables dropout: all units are available, and no additional scaling is needed because inverted dropout already scaled the retained activations during training.

Training metrics are therefore measured with dropout active, while validation metrics are normally measured without it. This difference can affect comparisons between them; it does not by itself establish whether a model is overfitting.

## Choosing a dropout rate

![A slide asking what proportion of neurons in a layer should be deactivated](image-3.png)

![Two hidden layers illustrated with a dropout rate of 0.5 each](image-4.png)

The dropout rate is the probability of dropping an activation, not an exact number of neurons to remove. A rate of `0.5` drops each activation with probability 50%; with only four neurons, a particular mask may drop a number other than two. Different layers can use different rates.

There is no universally best rate. `0.5` is a common starting point for dense layers, but lower rates can work better in some models. Compare rates against a no-dropout baseline using a validation set. Too much dropout can cause underfitting or slow training. Keep the test set for the final evaluation.

## Where to apply dropout

Dropout can be applied to input or hidden activations. In a convolutional neural network, adding it after dense hidden layers is a reasonable starting point. Convolutional layers can also overfit; for feature maps, consider spatial dropout, which drops entire channels, if experiments show it helps. Applying dropout to inputs can discard useful information and should be tested carefully.

Batch normalization is a different technique that normalizes activations and can also have a regularizing effect. It is not a universal replacement for dropout: the usefulness and placement of either depend on the architecture and validation results.

## Keras example

```python
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.models import Sequential

model = Sequential([
    Dense(64, activation="relu", input_shape=(100,)),
    Dropout(0.5),
    Dense(1, activation="sigmoid"),
])
```

This example expects 100 input features and produces a binary-classification probability. The dropout layer acts on the 64 hidden activations during training only. Choose the output layer, loss function, and input shape for the actual task; for a CNN, the dense layer typically follows the convolutional feature extractor.

**Takeaway:** Dropout is a simple way to reduce reliance on particular activations, but its rate and placement should be chosen by validation rather than assumed to work for every network.
