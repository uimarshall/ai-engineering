# Introduction to Convolutional Neural Networks

## Building on artificial neural networks

Convolutional neural networks (CNNs) are a type of artificial neural network. They use the same fundamental training ideas introduced earlier: information moves forward through the network, and errors are propagated backward to update its weights.

CNNs differ in their architecture. In particular, convolutional layers learn patterns from local regions of the input, making them well suited to image data.

## Why use CNNs?

For many regression and classification problems involving tabular data, classical machine learning algorithms such as linear or logistic regression and random forests can work well. Neural networks can model nonlinear relationships, but they are not the only models that can: random forests can also capture nonlinearity.

CNNs are especially useful for image-based tasks, where they can learn visual features directly from pixel data. Classical computer vision and machine learning methods can also tackle images, but CNNs have been particularly effective on many challenging visual recognition tasks.

## Example applications

- **Image classification:** distinguish between a muffin and a Chihuahua, or identify a plant from a photograph.
- **Object detection:** locate objects such as sharks in drone imagery.
- **Autonomous driving:** recognize features and objects in a vehicle's surroundings.
- **Medical imaging:** assist with identifying abnormalities in scans and X-rays; performance depends on the task and requires clinical validation.
- **Face and person detection:** find people in photos on smartphones and other devices.

CNNs can also be applied to non-image data; images are the focus of this section.

## Next steps

The next tutorial examines how a computer represents an image. A simple image recognition example will then illustrate the similarities and differences between CNNs and the neural networks studied previously.
