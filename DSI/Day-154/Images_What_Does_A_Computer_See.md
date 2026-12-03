# Images: What Does a Computer See?

## Images and pixels

A digital image is a grid of **pixels**. The letter S below is 8 pixels high and 8 pixels wide, giving it 64 pixels in total.

![An eight-by-eight pixel grid forming the letter S](image.png)

For a grayscale image, each pixel can be represented by an intensity value. In a common 8-bit representation, **0 is black**, **255 is white**, and values between them represent shades of gray.

![The letter S grid labeled with black pixels as 0 and white pixels as 255](image-1.png)

This example uses only black and white, but grayscale images can contain intermediate intensities. Other image formats and preprocessing methods can use different ranges.

## Grayscale images as arrays

An image can be represented in Python as an array of numbers. The grayscale apple below is 206 pixels high and 244 pixels wide, so its array has shape `(206, 244)`: one intensity value for each pixel.

![A grayscale apple and its pixel array with shape 206 by 244](image-2.png)

## Color images and channels

A common color representation uses three values per pixel: **red, green, and blue (RGB)**. These values form three color channels whose intensities combine to represent a pixel's color. For example, in 8-bit RGB, yellow is `(255, 255, 0)` and magenta is `(255, 0, 255)`.

The color apple below has an array shape of `(206, 244, 3)`: height, width, and three channels. Similarly, an 8-by-8 RGB image can have shape `(8, 8, 3)`.

![A color apple and its RGB pixel array with shape 206 by 244 by 3](image-3.png)

Array layouts and value ranges can vary by image format, library, and preprocessing; for example, some libraries place the channel dimension first.

## Why this matters for CNNs

Unlike the tabular examples studied previously, image inputs have spatial structure: the position of each pixel relative to its neighbors matters. A CNN uses these numerical values to learn useful visual features.

For example, to distinguish the letters D and S, or apples and bananas, a model must learn patterns that help tell them apart. People might describe fruit using features such as color and shape; CNN layers can learn visual patterns such as edges and combine them into more complex features useful for recognition.

The next step is to explore how CNNs transform pixel values into those learned features.
