# CNN Basics and Architecture

A **convolutional neural network (CNN)** is a type of neural network designed to recognize patterns in images. Instead of treating every pixel as unrelated, it looks at small neighboring regions and learns useful visual features—such as edges, shapes, and textures.

![CNN architecture: an input image passes through convolutional and pooling layers, then dense layers to predict a class](image-6.png)

## How the architecture works

1. **Input:** The image is represented as a grid of pixel values. A color image has separate red, green, and blue channels.
2. **Convolution:** Small learnable filters (also called kernels) slide across the image. Each filter responds to a visual pattern, producing a **feature map**. Early filters may detect simple edges; later layers can combine these into more complex patterns.
3. **Activation:** A function such as ReLU adds **non-linearity**—meaning the relationship between input and output is not just a straight-line, proportional change. This lets the network learn complex patterns; without it, stacking layers would still behave like one simple linear operation. ReLU, for example, changes `negative values` to `zero` and leaves `positive values unchanged`. It is commonly applied after convolution, though it is not shown as a separate stage in this diagram.
4. **Pooling:** A pooling operation reduces the size of feature maps while keeping prominent information. This makes later processing more manageable. Some modern CNNs use other downsampling methods or omit pooling layers.
5. **Flattening and dense layers:** The learned feature maps are converted into values that fully connected (dense) layers can use to combine evidence for each possible class.
6. **Output:** The final layer produces scores or probabilities for the classes. The network predicts the class with the strongest score—for example, “S” or “D” in the diagram.

During training, the CNN compares its predictions with the correct answers and adjusts its filter and layer weights to reduce errors. Convolution reuses the same filter across different image locations, helping the network detect a feature even when it appears in a different part of an image.
