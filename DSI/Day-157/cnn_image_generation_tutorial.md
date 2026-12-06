# Deep Learning Tutorial: Convolutional Neural Networks (CNNs) for Image Generation

**Level:** Beginner
**Framework:** PyTorch (with torchvision)
**What you'll build:** (1) a CNN Autoencoder that learns to compress and regenerate handwritten digits, and (2) a DCGAN — a CNN that _invents_ new digits from random noise.

---

## Table of Contents

1. [What is Image Generation?](#1-what-is-image-generation)
2. [Concepts You Need First](#2-concepts-you-need-first)
3. [Setting Up Your Environment](#3-setting-up-your-environment)
4. [The Dataset: MNIST Handwritten Digits](#4-the-dataset-mnist-handwritten-digits)
5. [Building Blocks Cheat Sheet](#5-building-blocks-cheat-sheet)
6. [Project 1 — CNN Autoencoder for Image Generation](#6-project-1--cnn-autoencoder-for-image-generation)
7. [Project 2 — DCGAN: a CNN that Generates Images from Noise](#7-project-2--dcgan-a-cnn-that-generates-images-from-noise)
8. [Common Errors and How to Fix Them](#8-common-errors-and-how-to-fix-them)
9. [Glossary](#9-glossary)
10. [What to Learn Next](#10-what-to-learn-next)

---

## 1. What is Image Generation?

**Image classification** answers the question: _"What is in this picture?"_
**Image generation** answers the opposite question: _"Can a neural network create a picture?"_

Instead of an image going **in** and a label coming **out**, a generative model takes something small and simple (usually a vector of random numbers, called a **noise vector** or **latent vector**) and produces an image going **out**.

```javascript
Classification:  image (28×28 pixels) ──CNN──> label ("7")
Generation:      noise (100 numbers)   ──CNN──> image (28×28 pixels)
```

In this tutorial we use **Convolutional Neural Networks (CNNs)** for generation. CNNs are a natural fit because images have local structure (edges, corners, textures), and convolutional layers are designed to detect and build such local patterns.

> **Two ways CNNs generate images (both covered here):**
>
> 1. **Autoencoder** — learns to _compress and reconstruct_ real images; you can then ask it to reconstruct slightly different inputs to get new-looking images.
> 2. **GAN (Generative Adversarial Network)** — two CNNs compete: a **Generator** makes fake images, a **Discriminator** tries to spot fakes. Over time the Generator becomes very good at producing realistic images.

---

## 2. Concepts You Need First

### 2.1 A 60-second CNN recap

A regular image is a grid of pixels. For a grayscale image like MNIST, it is a single channel (one number per pixel, 0–255). For a color image there are 3 channels (Red, Green, Blue).

A **convolutional layer** slides a small grid of learned weights (called a **kernel** or **filter**, typically 3×3 or 5×5) across the image. At each position it multiplies the kernel with the pixels underneath it and sums the result, producing one number in an **output feature map**. By learning different kernels, the layer learns to detect different patterns: one kernel might detect horizontal edges, another vertical edges, another curves.

```javascript
Input image (5×5)          Kernel (3×3)          Output feature map (3×3)
┌───┬───┬───┬───┬───┐      ┌───┬───┬───┐         ┌───┬───┬───┐
│ 1 │ 0 │ 1 │ 0 │ 1 │      │ w │ w │ w │         │ o │ o │ o │
├───┼───┼───┼───┼───┤  ×   ├───┼───┼───┤    =    ├───┼───┼───┤
│ 0 │ 1 │ 0 │ 1 │ 0 │      │ w │ w │ w │         │ o │ o │ o │
├───┼───┼───┼───┼───┤      ├───┼───┼───┤         ├───┼───┼───┤
│ 1 │ 0 │ 1 │ 0 │ 1 │      │ w │ w │ w │         │ o │ o │ o │
├───┼───┼───┼───┼───┤      └───┴───┴───┘         └───┴───┴───┘
│ 0 │ 1 │ 0 │ 1 │ 0 │
├───┼───┼───┼───┼───┤
│ 1 │ 0 │ 1 │ 0 │ 1 │
└───┴───┴───┴───┴───┘
```

### 2.2 Normal CNNs shrink images; generative CNNs grow them

Stacking many convolutional layers with **stride 2** (the kernel jumps 2 pixels at a time) makes the spatial dimensions _smaller_ while the number of channels grows. This is why classifiers end with a tiny, information-dense tensor.

```javascript
Classifier direction (shrinking):
28×28×1  ──conv──>  14×14×64  ──conv──>  7×7×128  ──conv──>  1×1×256  ──> class scores

Generator direction (growing) — we walk the same road backwards:
100 numbers  ──reshape──>  7×7×256  ──"un-conv"──>  14×14×128  ──"un-conv"──>  28×28×1
```

The operation that walks a convolution backwards is called a **transposed convolution** (a.k.a. **deconvolution** or **fractionally-strided convolution**). It takes a small input tensor and produces a larger one, while still learning weights the same way a normal convolution does.

### 2.3 The output-size formula (you will use this constantly)

For both `Conv2d` and `ConvTranspose2d`, the output height/width is:

```javascript
output_size = floor( (input_size + 2*padding - kernel_size) / stride ) + 1        # Conv2d
output_size = (input_size - 1)*stride - 2*padding + kernel_size (+ output_padding)  # ConvTranspose2d
```

You don't need to memorize these — the point is that **kernel size, stride, and padding together decide the output size**, and as a beginner your job is to pick them so that each layer's output size is what the _next_ layer expects. We will compute every shape together in the projects below.

### 2.4 The latent vector / noise vector

Neural networks only understand tensors (multi-dimensional arrays of numbers). To make an image "from nothing," we sample a vector of random numbers from a simple distribution (e.g., 100 numbers drawn from a standard normal distribution) and feed it to the generator CNN, which reshapes it into a small feature map and grows it into an image.

```javascript
torch.randn(100)  →  generator CNN  →  image
  random noise         learned math       fake digit
```

Think of the 100 numbers as 100 knobs. During training, the network learns which knob settings produce which kinds of images.

### 2.5 Two classic setups

- **Autoencoder:** an _encoder_ CNN compresses an image to a small code (the latent vector); a _decoder_ CNN (built from transposed convolutions) reconstructs the image. Training uses real images only — the model learns what digits look like. New images come from decoding codes that are similar to (or noisy versions of) real codes.
- **GAN (DCGAN here):** a _Generator_ CNN turns noise into fake images; a _Discriminator_ CNN judges real vs. fake. They train together in a minimax game: the Generator tries to fool the Discriminator, the Discriminator tries not to be fooled.

---

## 3. Setting Up Your Environment

You need Python 3.9+ and three packages: PyTorch, torchvision, and matplotlib.

```bash
# CPU-only install (fine for this tutorial):
pip install torch torchvision matplotlib

# If you have an NVIDIA GPU and want faster training, follow the selector at
# https://pytorch.org/get-started/locally/ to get the CUDA-enabled build.
```

### 3.1 The imports, explained line by line

Every module below is used later in this tutorial. Here is exactly why each one exists:

```python
import torch                      # The core deep-learning library: tensors (arrays on GPU/CPU),
                                  # automatic differentiation (computes gradients for us), and
                                  # the neural network building blocks.
                                  # "torch" = the whole framework; you call torch.tensor(...),
                                  # torch.randn(...), torch.device(...) etc.

import torch.nn as nn             # "nn" = submodule containing all neural-network LAYERS and
                                  # containers: nn.Conv2d, nn.ConvTranspose2d, nn.Linear,
                                  # nn.BatchNorm2d, nn.ReLU, nn.Module (base class every model
                                  # inherits from), and nn.functional (extra math ops).
                                  # Importing it "as nn" just gives a short alias.

import torch.optim as optim       # "optim" = optimization algorithms that UPDATE the weights
                                  # based on gradients. We use optim.Adam (adaptive learning
                                  # rate optimizer, very popular default).

import torchvision                # PyTorch's companion library for datasets and pretrained
                                  # models. We use it to DOWNLOAD the MNIST digit dataset
                                  # without any manual file handling.

import torchvision.transforms as transforms
                                  # "transforms" = image preprocessing tools (convert to tensor,
                                  # resize, normalize...). We chain them with transforms.Compose.

from torch.utils.data import DataLoader
                                  # DataLoader wraps a dataset and yields MINI-BATCHES of
                                  # (images, labels) ready for training. Handles shuffling,
                                  # parallel loading, and batching automatically.

import matplotlib.pyplot as plt   # Standard plotting library. We use it to VISUALIZE the
                                  # generated images so we can see what the network learned.

import numpy as np                # Numerical computing with Numpy arrays. We use it for one
                                  # small image-format conversion when plotting.
```

**Why `as nn` / `as optim` / `as transforms`?** These are just nicknames so you type `nn.Conv2d` instead of `torch.nn.Conv2d` hundreds of times. Purely cosmetic.

### 3.2 Device setup (CPU vs. GPU)

```python
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# torch.device(...) tells PyTorch WHERE to put tensors and run math.
# "cuda" = NVIDIA GPU (much faster). The ternary expression checks
# torch.cuda.is_available() (True if a GPU is present and drivers work);
# if not, it falls back to "cpu".
# Later we write .to(device) to move every model and batch there.
```

---

## 4. The Dataset: MNIST Handwritten Digits

MNIST contains 60,000 training images of handwritten digits (0–9), each a small 28×28 grayscale image. It is the "hello world" of image datasets: small, clean, and downloads automatically.

```python
# ---- 1. Define preprocessing ------------------------------------------
transform = transforms.Compose([
    # Compose chains several transforms; they run in order on each image.
    transforms.ToTensor(),
    # ToTensor(): converts a PIL Image (pixel values 0–255) into a torch tensor
    #             with shape (1, 28, 28) — (channels, height, width) — and scales
    #             pixel values from [0, 255] down to [0.0, 1.0]. Neural nets like
    #             small, normalized inputs.
    transforms.Normalize((0.5,), (0.5,))
    # Normalize((mean,), (std,)): rescales each pixel as  x' = (x - mean) / std.
    #   (0.5,) is the mean, (0.5,) is the std (one value each because 1 channel).
    #   This maps [0, 1] pixels to [-1, 1]. We do this because our Generator's
    #   final activation (Tanh) also outputs values in [-1, 1], so real and fake
    #   images live in the same numeric range — the Discriminator can compare them.
])

# ---- 2. Download and load the dataset ----------------------------------
train_dataset = torchvision.datasets.MNIST(
    root="./data",              # folder where the data is stored / downloaded to
    train=True,                 # True = the 60,000-image training split (we train on this)
    download=True,              # download automatically on first run; reuse the files later
    transform=transform,        # apply our preprocessing to every image when it is loaded
)

# ---- 3. Wrap it in a DataLoader -----------------------------------------
train_loader = DataLoader(
    train_dataset,
    batch_size=128,             # how many images per training step (mini-batch). 128 is a
                                # common default: small enough to fit in memory, large enough
                                # to give a stable estimate of the gradient.
    shuffle=True,               # randomize order every epoch so the model doesn't see the
                                # digits in the same sequence twice — prevents it from
                                # memorizing order instead of content.
    num_workers=2,              # load images in 2 background processes so the GPU/CPU never
                                # waits on disk reading. Use 0 on Windows if you hit errors.
)
```

**Key vocabulary from this block:**

| Term         | Meaning                                                                             |
| ------------ | ----------------------------------------------------------------------------------- |
| `batch_size` | Number of samples processed together in one forward/backward pass.                  |
| `epoch`      | One full pass through the entire training dataset (here: 60,000/128 ≈ 469 batches). |
| `shuffle`    | Randomize sample order each epoch.                                                  |
| `channels`   | The "depth" of an image tensor: 1 for grayscale, 3 for RGB.                         |

**Mini-batch math:** with 60,000 images and batch_size 128, one epoch = ceil(60000/128) = **469 batches**. The last batch has 60000 − 468×128 = 96 images (DataLoader just makes it smaller; that's fine).

---

## 5. Building Blocks Cheat Sheet

These are the layer types used in both projects. Read this table now; we will point back to it while building the networks.

### 5.1 `nn.Conv2d` — shrinking feature extractor

```python
nn.Conv2d(in_channels, out_channels, kernel_size, stride=1, padding=0)
```

| Parameter      | Meaning                                                                                    | Typical generative-CNN use |
| -------------- | ------------------------------------------------------------------------------------------ | -------------------------- |
| `in_channels`  | How many channels the input tensor has (1 for grayscale, 3 for RGB).                       | 1 for MNIST input          |
| `out_channels` | How many **different filters** to learn = how many output feature maps.                    | 64 or 128                  |
| `kernel_size`  | Size of the sliding window, e.g., `3` = 3×3, `4` = 4×4.                                    | 3, 4, or 5                 |
| `stride`       | How many pixels the window jumps each step. `stride=2` **halves** the spatial size.        | 2 (to shrink)              |
| `padding`      | Zeros added around the border. `padding=1` with kernel 3 keeps size unchanged at stride 1. | 0 or 1                     |

Output size (height and width): `floor((input + 2·padding − kernel) / stride) + 1`

**Example:** `nn.Conv2d(1, 64, kernel_size=4, stride=2, padding=1)` on a 28×28 image gives

`floor((28 + 2 − 4)/2) + 1 = 14`, so the output shape is **(64, 14, 14)**.

### 5.2 `nn.ConvTranspose2d` — growing feature builder

```python
nn.ConvTranspose2d(in_channels, out_channels, kernel_size, stride=2, padding=1)
```

This is the **generator's main tool**. It does the opposite journey of `Conv2d`: small input map → larger output map, while still learning weights. The most common recipe to **double** spatial size is `kernel_size=4, stride=2, padding=1` (a.k.a. the "DCGAN upsampling recipe"):

| Input         | Layer                                               | Output        |
| ------------- | --------------------------------------------------- | ------------- |
| (256, 7, 7)   | `ConvTranspose2d(256, 128, 4, stride=2, padding=1)` | (128, 14, 14) |
| (128, 14, 14) | `ConvTranspose2d(128, 64, 4, stride=2, padding=1)`  | (64, 28, 28)  |
| (64, 28, 28)  | `ConvTranspose2d(64, 1, 3, stride=1, padding=1)`    | (1, 28, 28)   |

Check the last row with the formula: `(28 − 1)·1 − 2·1 + 3 = 28`. ✅ Size preserved while channels shrink to 1 (grayscale image).

> **Beginner warning:** despite the nickname "deconvolution," `ConvTranspose2d` is _not_ a mathematical inverse of `Conv2d`. It simply has the opposite size behavior. Don't worry about the theory yet — just remember it **upsamples**.

### 5.3 Normalization and activation layers

```python
nn.BatchNorm2d(num_features)   # Normalizes each channel to mean 0 / variance 1 across the
                               # batch. Stabilizes and speeds up training; standard in GANs.
                               # num_features = number of channels coming in.

nn.ReLU(inplace=True)          # Activation: negative values → 0, positives kept.
                               # Adds non-linearity so the network can learn curves, not
                               # just straight-line combinations. "inplace=True" reuses
                               # memory (minor optimization).

nn.LeakyReLU(0.2, inplace=True)# Like ReLU but negatives are multiplied by 0.2 instead of
                               # zeroed — lets small gradients flow for negative inputs.
                               # Prevents "dead neurons"; standard in GAN discriminators.

nn.Tanh()                      # Squashes values into [-1, 1]. We use it as the GENERATOR's
                               # last layer so fake images match the [-1, 1] range of our
                               # normalized real images.

nn.Sigmoid()                   # Squashes values into [0, 1]. Used at the end of the
                               # DISCRIMINATOR: interpret output as "probability this image
                               # is real."
```

**Why activations are needed at all:** stacking only convolution layers would be equivalent to one big linear transformation — it could never learn anything non-trivial. Activations inject the "bends" that let networks approximate complex shapes.

### 5.4 Fully-connected layers

```python
nn.Linear(in_features, out_features)
# A classic "dense" layer: every input number connects to every output number.
# Used to map a 100-dim noise vector into something a CNN can reshape into a feature map,
# and to produce the Discriminator's final real/fake score.
```

### 5.5 Loss and optimizer

```python
criterion = nn.BCELoss()
# Binary Cross-Entropy: the standard loss for "real vs. fake" (two-class) problems.
# It compares the network's probability (after Sigmoid) with the target (1 = real, 0 = fake)
# and returns a number: the higher, the more wrong.

optimizer = optim.Adam(model.parameters(), lr=2e-4, betas=(0.5, 0.999))
# Adam updates weights using gradients. Parameters:
#   model.parameters() = the list of all learnable weights/biases in the model
#   lr=2e-4            = learning rate: step size for weight updates (small = careful)
#   betas=(0.5, 0.999) = momentum settings; DCGAN paper found 0.5 works better than the
#                        default 0.9 for the first momentum
```

### 5.6 `nn.Module` — the base class every model inherits from

Every model in PyTorch is written as:

```python
class MyModel(nn.Module):            # inherit the machinery (parameter tracking, .to(device),
                                     # .eval()/.train(), saving/loading)
    def __init__(self):              # constructor: DEFINE all layers here
        super().__init__()           # mandatory: initializes nn.Module properly
        self.conv1 = nn.Conv2d(...)  # store layers as attributes so PyTorch registers them

    def forward(self, x):            # REQUIRED: defines the computation (the "recipe")
        x = self.conv1(x)            # layers are CALLED here, in the order data flows
        return x
```

- `__init__` stores the layers (the _ingredients_).
- `forward(x)` describes how data flows through them (the _recipe_). PyTorch calls `forward` automatically when you write `model(x)`.
- You **never** call `model.forward(x)` yourself.

---

## 6. Project 1 — CNN Autoencoder for Image Generation

An autoencoder has two CNN halves:

```javascript
image ──> [ENCODER: Conv layers, shrinking] ──> latent code (small vector)
                                                        │
image <── [DECODER: ConvTranspose layers, growing] <────┘
```

It is trained with one simple goal: **the output image should look like the input image**. The network is forced to compress 784 pixels (28×28) into just 64 numbers in the middle, then rebuild the image — so the code learns to capture "what makes a digit a digit."

### 6.1 The Encoder (image → 64 numbers)

```python
class Encoder(nn.Module):
    def __init__(self, latent_dim=64):
        super().__init__()
        # Block 1: 28x28 grayscale image -> 14x14 feature map with 32 channels
        self.block1 = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, stride=2, padding=1),
            # in_channels=1 (grayscale), out_channels=32 (32 learned filters),
            # kernel 3x3, stride 2 halves 28 -> 14, padding 1 keeps the border pixels
            nn.BatchNorm2d(32),      # normalize the 32 channels for stable training
            nn.ReLU(inplace=True),   # non-linearity
        )
        # Block 2: 14x14x32 -> 7x7x64
        self.block2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, stride=2, padding=1),
            # 32 input channels -> 64 output channels; 14 -> 7 spatially
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
        )
        # Head: flatten 7x7x64 = 3136 numbers, compress to latent_dim numbers
        self.fc = nn.Linear(64 * 7 * 7, latent_dim)
        # 64*7*7 = 3136 input features; latent_dim=64 output features
        # The network must squeeze ALL digit information through this narrow 64-number
        # bottleneck — that is what forces it to learn the essence of digits.

    def forward(self, x):
        x = self.block1(x)   # (batch, 1, 28, 28)  -> (batch, 32, 14, 14)
        x = self.block2(x)   # (batch, 32, 14, 14) -> (batch, 64, 7, 7)
        x = x.flatten(start_dim=1)  # (batch, 64, 7, 7) -> (batch, 3136)
        # flatten collapses all dimensions after the batch dim into one long vector,
        # so each image becomes a flat list of 3136 numbers.
        x = self.fc(x)       # (batch, 3136) -> (batch, 64)  THE LATENT CODE
        return x
```

### 6.2 The Decoder (64 numbers → image)

This is our first true **generative** CNN: it uses `ConvTranspose2d` to grow a code back into an image.

```python
class Decoder(nn.Module):
    def __init__(self, latent_dim=64):
        super().__init__()
        # Expand the 64-number code back to 3136 numbers, then reshape to 64 channels
        self.fc = nn.Linear(latent_dim, 64 * 7 * 7)
        # 64 -> 3136; we will reshape (batch, 3136) into (batch, 64, 7, 7) in forward()

        # Upsampling block 1: 7x7x64 -> 14x14x32  (transposed conv DOUBLES the size)
        self.up1 = nn.Sequential(
            nn.ConvTranspose2d(64, 32, kernel_size=4, stride=2, padding=1),
            # in 64 channels, out 32 channels; kernel 4 + stride 2 + padding 1 is the
            # standard "double the spatial size" recipe: 7 -> 14
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )
        # Upsampling block 2: 14x14x32 -> 28x28x16
        self.up2 = nn.Sequential(
            nn.ConvTranspose2d(32, 16, kernel_size=4, stride=2, padding=1),
            # 14 -> 28 spatially; channels 32 -> 16
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True),
        )
        # Output layer: 28x28x16 -> 28x28x1 (one channel = grayscale)
        self.out = nn.Sequential(
            nn.Conv2d(16, 1, kernel_size=3, stride=1, padding=1),
            # a plain convolution (no size change: 3-2-1 keeps 28x28) that mixes the
            # 16 feature maps down into a single grayscale image
            nn.Tanh(),
            # squash pixels into [-1, 1] to match our normalized input images
        )

    def forward(self, z):
        z = self.fc(z)                        # (batch, 64) -> (batch, 3136)
        z = z.view(-1, 64, 7, 7)              # reshape flat vectors into 64 feature maps
        # view(-1, 64, 7, 7): -1 means "infer the batch size automatically";
        # the total elements must match: 64*7*7 = 3136 ✓
        z = self.up1(z)                       # (batch, 64, 7, 7)  -> (batch, 32, 14, 14)
        z = self.up2(z)                       # (batch, 32, 14, 14) -> (batch, 16, 28, 28)
        z = self.out(z)                       # (batch, 16, 28, 28) -> (batch, 1, 28, 28)
        return z
```

### 6.3 Training the autoencoder

```python
# Hyperparameters: the knobs we set by hand before training
latent_dim = 64
batch_size = 128
epochs = 10
learning_rate = 1e-3

# Build models and move them to GPU (or CPU)
encoder = Encoder(latent_dim).to(device)
decoder = Decoder(latent_dim).to(device)
# .to(device) moves ALL model parameters to the GPU tensor if available

# One optimizer for BOTH halves (they train together as a team)
params = list(encoder.parameters()) + list(decoder.parameters())
optimizer = optim.Adam(params, lr=learning_rate)
# .parameters() yields every weight/bias tensor; we concatenate both lists so one
# optimizer updates encoder and decoder jointly

# Loss: Mean Squared Error — average squared difference between input and output pixels
criterion = nn.MSELoss()

for epoch in range(epochs):
    total_loss = 0.0
    for images, _ in train_loader:
        # images: (batch, 1, 28, 28) already transformed to [-1, 1]; we ignore labels (_)
        images = images.to(device)          # move batch to GPU/CPU

        # ---- Forward pass ----
        z = encoder(images)                 # compress to (batch, 64)
        recon = decoder(z)                  # rebuild to (batch, 1, 28, 28)

        # ---- Loss ----
        loss = criterion(recon, images)     # how different is the rebuild from the original?

        # ---- Backward pass + weight update ----
        optimizer.zero_grad()   # clear OLD gradients (PyTorch accumulates by default)
        loss.backward()         # compute NEW gradients of the loss w.r.t. every weight
        optimizer.step()        # update all weights one small step against the gradient

        total_loss += loss.item()  # .item() converts the 1-element tensor to a Python float
    print(f"Epoch {epoch+1}/{epochs}  loss={total_loss/len(train_loader):.4f}")
    # len(train_loader) = number of batches per epoch (469), so we print the AVERAGE loss
```

After ~10 epochs the autoencoder rebuilds digits quite well — blurry, but recognizable. Blurriness is typical: MSE averages over all plausible explanations of an image.

### 6.4 "Generating" images with the trained autoencoder

The autoencoder's decoder can also be used as a **generator**: feed it codes it never saw and see what comes out.

```python
encoder.eval()   # evaluation mode: disables dropout/batch-norm training behavior
decoder.eval()   # (important: BatchNorm behaves differently in train vs. eval!)
with torch.no_grad():
    # no_grad(): tells PyTorch "we are not training, don't compute gradients"
    # — saves a lot of memory and computation during pure inference
    real_batch, _ = next(iter(train_loader))          # grab one batch of real images
    real_batch = real_batch.to(device)
    z_real = encoder(real_batch)                      # their true latent codes (batch, 64)

    # Strategy A: decode the real codes  -> should look like the inputs
    recon = decoder(z_real)

    # Strategy B: decode CODES BETWEEN two real codes -> morphing digits!
    t = 0.5                                          # interpolation factor: 0.0 -> img A, 1.0 -> img B
    z_between = (1 - t) * z_real[0] + t * z_real[1]  # linear interpolation in latent space
    morph = decoder(z_between.unsqueeze(0))          # add a batch dimension back: (64,) -> (1, 64)

    # Strategy C: decode random codes -> novel (noisy) digit-like images
    z_random = torch.randn(16, latent_dim).to(device)  # 16 fresh random codes
    generated = decoder(z_random)
```

**Plotting helper** (used throughout the tutorial):

```python
def show_images(tensor, title="", ncols=8):
    # tensor: (N, 1, 28, 28) images in [-1, 1]
    imgs = tensor.detach().cpu().numpy()          # move to CPU, drop gradients, -> numpy
    imgs = (imgs + 1) / 2                          # map [-1, 1] back to [0, 1] for display
    n = len(imgs)
    nrows = (n + ncols - 1) // ncols               # compute grid rows, round up
    plt.figure(figsize=(ncols, nrows))
    for i in range(n):
        plt.subplot(nrows, ncols, i + 1)           # select grid cell i+1
        plt.imshow(imgs[i][0], cmap="gray")        # show channel 0 as grayscale
        plt.axis("off")
    plt.suptitle(title)
    plt.show()
```

Run `show_images(generated, "Random-code generations")` to see what Strategy C produces.

---

## 7. Project 2 — DCGAN: a CNN that Generates Images from Noise

A **GAN** trains two networks at once:

- The **Generator (G)** is a generative CNN: `noise (100,) → fake image (1,28,28)`.
- The **Discriminator (D)** is a normal CNN classifier: `image → probability of being real`.

They play a game. D learns to tell real MNIST digits from G's fakes. G learns to make fakes that D can't distinguish. At equilibrium, G produces digits that look real.

**DCGAN** = "Deep Convolutional GAN" — the landmark 2015 architecture that established the modern recipe: strided convolutions in D, transposed convolutions + BatchNorm in G, `Tanh` output, `LeakyReLU` activations.

### 7.1 The Generator CNN (noise → fake image)

```python
class Generator(nn.Module):
    def __init__(self, noise_dim=100, feature_maps=64):
        super().__init__()
        # Step 0: turn the 100-number noise vector into a small 3D feature map
        self.fc = nn.Linear(noise_dim, feature_maps * 8 * 7 * 7)
        # 100 -> 64*8*49 = 25088 numbers; we reshape these to (512, 7, 7) below.
        # feature_maps*8 = 512 channels gives the network plenty of "raw material"
        # to carve a digit out of.

        self.main = nn.Sequential(
            # Upsample 1: (512, 7, 7) -> (256, 14, 14)
            nn.ConvTranspose2d(feature_maps * 8, feature_maps * 4,
                               kernel_size=4, stride=2, padding=1),
            # in 512 channels -> out 256 channels; 4/2/1 recipe doubles 7 -> 14
            nn.BatchNorm2d(feature_maps * 4),   # stabilize the 256 channels
            nn.ReLU(inplace=True),

            # Upsample 2: (256, 14, 14) -> (128, 28, 28)
            nn.ConvTranspose2d(feature_maps * 4, feature_maps * 2,
                               kernel_size=4, stride=2, padding=1),
            nn.BatchNorm2d(feature_maps * 2),
            nn.ReLU(inplace=True),

            # Shrink channels to 1 WITHOUT changing spatial size: 28x28x128 -> 28x28x1
            nn.Conv2d(feature_maps * 2, 1, kernel_size=3, stride=1, padding=1),
            # plain conv: (28+2-3)/1+1 = 28, size preserved; channels 128 -> 1
            nn.Tanh(),
            # final image pixels in [-1, 1], matching the normalized real images
        )

    def forward(self, z):
        z = self.fc(z)                       # (batch, 100) -> (batch, 25088)
        z = z.view(-1, 512, 7, 7)            # reshape to (batch, 512, 7, 7)
        # note: 512 = feature_maps*8; writing the number directly keeps the view simple
        z = self.main(z)                     # grow to (batch, 1, 28, 28)
        return z
```

**Shape journey summary** (batch size B):

```javascript
(B, 100) ─fc→ (B, 25088) ─view→ (B, 512, 7, 7) ─ConvT→ (B, 256, 14, 14)
          ─ConvT→ (B, 128, 28, 28) ─Conv→ (B, 1, 28, 28)  [Tanh, pixels in [-1,1]]
```

### 7.2 The Discriminator CNN (image → real/fake score)

```python
class Discriminator(nn.Module):
    def __init__(self, feature_maps=64):
        super().__init__()
        self.main = nn.Sequential(
            # Block 1: (1, 28, 28) -> (64, 14, 14). NO BatchNorm on the first block
            # (DCGAN convention: keeps early features stable).
            nn.Conv2d(1, feature_maps, kernel_size=4, stride=2, padding=1),
            # 28 -> 14 (halved), 1 -> 64 channels
            nn.LeakyReLU(0.2, inplace=True),

            # Block 2: (64, 14, 14) -> (128, 7, 7)
            nn.Conv2d(feature_maps, feature_maps * 2, kernel_size=4, stride=2, padding=1),
            nn.BatchNorm2d(feature_maps * 2),
            nn.LeakyReLU(0.2, inplace=True),

            # Block 3: (128, 7, 7) -> (256, 4, 4)   -- shrink a bit more for a summary
            nn.Conv2d(feature_maps * 2, feature_maps * 4, kernel_size=4, stride=2, padding=1),
            # (7 + 2 - 4)/2 + 1 = floor(5/2)+1 = 4  -> 4x4 spatial
            nn.BatchNorm2d(feature_maps * 4),
            nn.LeakyReLU(0.2, inplace=True),

            # Verdict: 4*4*256 = 4096 numbers -> 1 score
            nn.Flatten(),                          # (B, 256, 4, 4) -> (B, 4096)
            nn.Linear(feature_maps * 4 * 4 * 4, 1),# one logit: high = "looks real"
            nn.Sigmoid(),                          # logit -> probability in [0, 1]
        )

    def forward(self, img):
        return self.main(img)   # (B, 1, 28, 28) -> (B, 1) probability of "real"
```

> **Design symmetry to notice:** G grows 7→14→28 with `ConvTranspose2d(4,2,1)` while D shrinks 28→14→7→4 with `Conv2d(4,2,1)` — nearly mirror images of each other, which is exactly the DCGAN idea.

### 7.3 Training the GAN — the two-player loop

This is the most unusual part for beginners: **each batch updates D first, then G**, using two different "fake labels" tricks.

```python
noise_dim = 100
epochs = 20                # 20 epochs ≈ 9,380 generator/discriminator updates; ~minutes on CPU
                           # (use 2–3 epochs for a quick smoke test)

netG = Generator(noise_dim).to(device)
netD = Discriminator().to(device)

optG = optim.Adam(netG.parameters(), lr=2e-4, betas=(0.5, 0.999))
optD = optim.Adam(netD.parameters(), lr=2e-4, betas=(0.5, 0.999))
# separate optimizers: G and D have different losses and update at different times

criterion = nn.BCELoss()
# takes probabilities (after Sigmoid) and 0/1 targets

real_label = 1.0
fake_label = 0.0

for epoch in range(epochs):
    for i, (real_imgs, _) in enumerate(train_loader):
        real_imgs = real_imgs.to(device)
        batch_size_now = real_imgs.size(0)     # 128, except the last smaller batch

        # ---------- labels: (batch, 1) tensors filled with 1s (real) or 0s (fake)
        real_targets = torch.full((batch_size_now, 1), real_label, device=device)
        fake_targets = torch.full((batch_size_now, 1), fake_label, device=device)
        # torch.full(shape, value) creates a tensor of that shape filled with value;
        # device=device puts it on the same device as the images

        # =================== (A) TRAIN THE DISCRIMINATOR ===================
        ## A1: show D real images, teach it to say "real" (target = 1)
        netD.zero_grad()                            # clear D's old gradients
        output_real = netD(real_imgs)               # D's probability that real imgs are real
        lossD_real = criterion(output_real, real_targets)   # penalize wrong "fake" verdicts

        ## A2: show D fake images from G, teach it to say "fake" (target = 0)
        noise = torch.randn(batch_size_now, noise_dim, device=device)
        # fresh random codes for this batch; randn = standard normal distribution
        fake_imgs = netG(noise)                     # generate fakes (no grad needed here:
                                                    # we only train D in this half)
        output_fake = netD(fake_imgs.detach())
        # .detach(): cut fake_imgs off from G's computation graph so that gradients
        # flow into D's weights ONLY — G must not be updated in D's training step
        lossD_fake = criterion(output_fake, fake_targets)

        ## A3: combine and update D
        lossD = lossD_real + lossD_fake             # total D loss: must handle both classes
        lossD.backward()                            # gradients for D's weights
        optD.step()                                 # update D

        # =================== (B) TRAIN THE GENERATOR ===================
        ## Goal: make G produce fakes that D confidently calls REAL.
        ## Trick: keep D frozen, feed fakes through D, and compute loss against
        ##        the REAL label (1.0) — so improving the loss means "fooling D".
        netG.zero_grad()
        output = netD(fake_imgs)                    # reuse fakes; grad now flows through D
                                                    # (which is frozen as a measuring stick)
        lossG = criterion(output, real_targets)     # we WANT output ≈ 1 here
        lossG.backward()                            # gradients flow into G's weights
        optG.step()                                 # update G

        # ---------- logging ----------
        if i % 100 == 0:
            print(f"Epoch {epoch+1}/{epochs} batch {i:3d}  "
                  f"lossD={lossD.item():.3f}  lossG={lossG.item():.3f}")

    # ---------- visualize progress once per epoch ----------
    with torch.no_grad():
        test_noise = torch.randn(16, noise_dim, device=device)
        show_images(netG(test_noise), f"Epoch {epoch+1} generated digits")
```

### 7.4 How to read the training output

| Signal  | Healthy behavior                                                                                                                                           |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `lossD` | Hovers around **0.5–1.0**. ≈0.69 (ln 2) means D is guessing (50/50) — G is keeping up. Near 0 means D crushes G (bad); near 2+ means D is lost (also bad). |
| `lossG` | Often **rises** while G is learning to exploit D's weaknesses — that's normal. Persistent extreme values (like >10) mean instability.                      |
| Images  | Should evolve from gray noise → blobby shapes → digit-like forms over epochs.                                                                              |

**GAN training is notoriously unstable.** If you get mode collapse (the same digit over and over) or pure noise after many epochs, try: fewer epochs on MNIST (it learns fast), lower learning rate (1e-4), or simply re-running — randomness matters a lot in GANs.

### 7.5 Generate a final grid

```python
netG.eval()
with torch.no_grad():
    final_noise = torch.randn(64, noise_dim, device=device)  # 64 fresh noise vectors
    final_grid = netG(final_noise)
show_images(final_grid, "Final DCGAN samples", ncols=8)
```

Because the noise vector is continuous, **similar noise → similar digits**. Try sorting or interpolating between two noise vectors to morph one digit into another.

---

## 8. Common Errors and How to Fix Them

| Error / symptom                                                       | Cause                                                         | Fix                                                                                                    |
| --------------------------------------------------------------------- | ------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `RuntimeError: Expected 4-dimensional input... but got 3-dimensional` | You fed a `(batch, 28, 28)` tensor into a Conv2d layer        | Conv2d needs `(batch, channels, height, width)` — use `x.unsqueeze(1)` or keep images as loaded        |
| `RuntimeError: size mismatch, m1: [128 x 3136], m2: [12544 x 64]`     | Flattened feature count doesn't match `nn.Linear` input       | Recompute `channels*height*width` after the conv blocks; print shapes with `print(x.shape)` in forward |
| `RuntimeError: Tensor on device cuda:0, expected device cpu`          | Model and data on different devices                           | Call `.to(device)` on **both** the model and every batch                                               |
| GAN outputs only identical images (mode collapse)                     | Generator found one image that fools D                        | Lower `lr`, reduce epochs, re-seed; GAN instability is normal                                          |
| Loss becomes `nan`                                                    | Learning rate too high, or inputs not normalized              | Ensure `Normalize((0.5,), (0.5,))`; try `lr=1e-4`                                                      |
| Black screen in plots                                                 | Forgetting `(x+1)/2` denormalization, or missing `plt.show()` | Images are in [-1, 1]; map back to [0, 1] before `imshow`                                              |
| Slow first epoch                                                      | `download=True` fetching MNIST + CPU training                 | Subsequent runs skip the download; GPU build speeds training 10×+                                      |

**The #1 debugging habit:** put `print(x.shape)` at each step of `forward()` the first time you run a new architecture. Almost every shape bug is visible immediately.

---

## 9. Glossary

| Term                                         | Plain-English meaning                                                                                                  |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| **tensor**                                   | A multi-dimensional array; the only data type neural networks use                                                      |
| **channel**                                  | One "slice" of an image tensor (1 = grayscale, 3 = RGB; in hidden layers, channels = learned feature types)            |
| **feature map**                              | The output of one filter across the whole image — a map of "where this pattern appears"                                |
| **kernel / filter**                          | The small learned weight grid a convolution slides over the image                                                      |
| **stride**                                   | How far the kernel jumps each step; stride 2 halves spatial size                                                       |
| **padding**                                  | Border of zeros added around the input, controlling output size                                                        |
| **ConvTranspose2d**                          | Learnable upsampling layer; the generator's main building block                                                        |
| **BatchNorm2d**                              | Normalizes channels across the batch for stable, fast training                                                         |
| **activation (ReLU/LeakyReLU/Tanh/Sigmoid)** | Non-linear function applied element-wise; gives the network its expressive power and, in G/Tanh, sets the output range |
| **latent space / noise vector**              | A compact vector of numbers encoding an image (or sampled to create one)                                               |
| **epoch / batch / iteration**                | One pass over all data / one group of samples / one weight update                                                      |
| **gradient**                                 | Direction of steepest increase of the loss; we step opposite to it                                                     |
| **backpropagation**                          | The algorithm that computes all gradients via the chain rule                                                           |
| **optimizer (Adam)**                         | The rule that turns gradients into weight updates                                                                      |
| **loss**                                     | A single number measuring how wrong the network is                                                                     |
| **GAN**                                      | Two networks (Generator + Discriminator) trained adversarially                                                         |
| **autoencoder**                              | Encoder + Decoder trained to reproduce the input, learning a compact code                                              |

---

## 10. What to Learn Next

1. **VAE (Variational Autoencoder)** — like the autoencoder, but the latent code becomes a _probability distribution_, giving much smoother generation and a well-behaved latent space.
2. **Conditional GAN (cGAN)** — feed the digit label (0–9) into the Generator so you can _choose_ which digit to create.
3. **DCGAN on CIFAR-10 or a custom dataset** — swap MNIST for 32×32 color images to see the same ideas at 3 channels (`Conv2d(3, ...)`).
4. **Progressive growing / StyleGAN** — how modern GANs generate photorealistic faces at 1024×1024.
5. **Diffusion models** — the current state of the art in image generation (DALL·E, Stable Diffusion); conceptually different, built on the same tensors and convolutions you now understand.

---

### Appendix: The complete runnable script

The companion file `cnn_image_generation.py` in this folder contains both projects as one end-to-end script you can run with:

```bash
python cnn_image_generation.py
```
