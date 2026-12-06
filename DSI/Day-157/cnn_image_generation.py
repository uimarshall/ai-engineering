"""
cnn_image_generation.py
=======================
Companion script for the tutorial "CNNs for Image Generation".
Contains two runnable projects:
  Project 1 - CNN Autoencoder (compress + regenerate MNIST digits)
  Project 2 - DCGAN (generate digits from random noise)

Run:  python cnn_image_generation.py
Requires: torch, torchvision, matplotlib   (pip install torch torchvision matplotlib)
Tip:  set EPOCHS_* smaller for a quick smoke test.
"""

import matplotlib.pyplot as plt  # visualization of generated images

# ---- Imports -------------------------------------------------------------
import torch  # core DL library: tensors, autograd, GPU support
import torch.nn as nn  # layers & model base class (Conv2d, Linear, Module...)
import torch.optim as optim  # weight-update algorithms (Adam)
import torchvision  # ready-made datasets (MNIST) & pretrained models
import torchvision.transforms as transforms  # image preprocessing pipeline
from torch.utils.data import DataLoader  # mini-batch loader with shuffling

# ---- Global settings -----------------------------------------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
EPOCHS_AE = 5  # epochs for the autoencoder (10 for better quality)
EPOCHS_GAN = 5  # epochs for the DCGAN (20 for better quality)
BATCH_SIZE = 128
NOISE_DIM = 100


def show_images(tensor, title="", ncols=8):
    """Display a grid of (N, 1, 28, 28) images living in [-1, 1]."""
    imgs = tensor.detach().cpu().numpy()  # to CPU, no grad, -> numpy array
    imgs = (imgs + 1) / 2  # denormalize [-1,1] -> [0,1]
    n = len(imgs)
    nrows = (n + ncols - 1) // ncols  # grid rows, rounded up
    plt.figure(figsize=(ncols, nrows))
    for i in range(n):
        plt.subplot(nrows, ncols, i + 1)
        plt.imshow(imgs[i][0], cmap="gray")  # channel 0 as grayscale
        plt.axis("off")
    plt.suptitle(title)
    plt.show()


# ---- Dataset -------------------------------------------------------------
def get_dataloader(batch_size=BATCH_SIZE):
    """Download MNIST and return a shuffled mini-batch loader."""
    transform = transforms.Compose(
        [
            transforms.ToTensor(),  # PIL image -> (1,28,28) float tensor in [0,1]
            transforms.Normalize(
                (0.5,), (0.5,)
            ),  # [0,1] -> [-1,1] to match Tanh output range
        ]
    )
    dataset = torchvision.datasets.MNIST(
        root="./data", train=True, download=True, transform=transform
    )
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=2)
    return loader


# ===========================================================================
# Project 1: CNN Autoencoder
# ===========================================================================
class Encoder(nn.Module):
    """image (1,28,28) -> latent code (latent_dim,)"""

    def __init__(self, latent_dim=64):
        super().__init__()
        self.block1 = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, stride=2, padding=1),  # 28x28 -> 14x14
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )
        self.block2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, stride=2, padding=1),  # 14x14 -> 7x7
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
        )
        self.fc = nn.Linear(64 * 7 * 7, latent_dim)  # 3136 -> latent bottleneck

    def forward(self, x):
        x = self.block1(x)  # (B, 32, 14, 14)
        x = self.block2(x)  # (B, 64, 7, 7)
        x = x.flatten(start_dim=1)  # (B, 3136)
        return self.fc(x)  # (B, latent_dim)


class Decoder(nn.Module):
    """latent code (latent_dim,) -> image (1,28,28); ConvTranspose2d grows the map"""

    def __init__(self, latent_dim=64):
        super().__init__()
        self.fc = nn.Linear(latent_dim, 64 * 7 * 7)  # 64 -> 3136
        self.up1 = nn.Sequential(
            nn.ConvTranspose2d(64, 32, kernel_size=4, stride=2, padding=1),  # 7 -> 14
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
        )
        self.up2 = nn.Sequential(
            nn.ConvTranspose2d(32, 16, kernel_size=4, stride=2, padding=1),  # 14 -> 28
            nn.BatchNorm2d(16),
            nn.ReLU(inplace=True),
        )
        self.out = nn.Sequential(
            nn.Conv2d(16, 1, kernel_size=3, stride=1, padding=1),  # 28x28 kept
            nn.Tanh(),  # pixels in [-1, 1]
        )

    def forward(self, z):
        z = self.fc(z)  # (B, 3136)
        z = z.view(-1, 64, 7, 7)  # reshape to feature maps (B, 64, 7, 7)
        z = self.up1(z)  # (B, 32, 14, 14)
        z = self.up2(z)  # (B, 16, 28, 28)
        return self.out(z)  # (B, 1, 28, 28)


def train_autoencoder(loader):
    print("\n=== PROJECT 1: CNN AUTOENCODER ===")
    latent_dim = 64
    encoder = Encoder(latent_dim).to(device)
    decoder = Decoder(latent_dim).to(device)
    params = list(encoder.parameters()) + list(decoder.parameters())
    optimizer = optim.Adam(params, lr=1e-3)
    criterion = nn.MSELoss()  # pixel-wise difference original vs. rebuild

    for epoch in range(EPOCHS_AE):
        total = 0.0
        for images, _ in loader:
            images = images.to(device)
            z = encoder(images)  # compress
            recon = decoder(z)  # rebuild
            loss = criterion(recon, images)
            optimizer.zero_grad()  # clear old gradients
            loss.backward()  # compute gradients
            optimizer.step()  # update weights
            total += loss.item()
        print(
            f"Epoch {epoch + 1}/{EPOCHS_AE}  avg MSE loss = {total / len(loader):.4f}"
        )

    # --- Use the decoder as a generator ---
    encoder.eval()
    decoder.eval()
    with torch.no_grad():  # inference only: no gradients needed
        real_batch, _ = next(iter(loader))
        real_batch = real_batch.to(device)
        z_real = encoder(real_batch)
        show_images(decoder(z_real), "Autoencoder reconstructions", ncols=8)

        z_random = torch.randn(16, latent_dim, device=device)
        show_images(decoder(z_random), "Autoencoder: decoding RANDOM codes", ncols=8)

        # Interpolation: morph digit A into digit B through latent space
        t = 0.5
        z_between = (1 - t) * z_real[0] + t * z_real[1]
        show_images(
            decoder(z_between.unsqueeze(0)), "Latent-space morph (t=0.5)", ncols=1
        )


# ===========================================================================
# Project 2: DCGAN
# ===========================================================================
class Generator(nn.Module):
    """noise (100,) -> fake image (1,28,28) built from transposed convolutions"""

    def __init__(self, noise_dim=NOISE_DIM, fm=64):
        super().__init__()
        self.fc = nn.Linear(noise_dim, fm * 8 * 7 * 7)  # 100 -> 25088 = 512*7*7
        self.main = nn.Sequential(
            nn.ConvTranspose2d(fm * 8, fm * 4, 4, stride=2, padding=1),  # 7x7 -> 14x14
            nn.BatchNorm2d(fm * 4),
            nn.ReLU(inplace=True),
            nn.ConvTranspose2d(
                fm * 4, fm * 2, 4, stride=2, padding=1
            ),  # 14x14 -> 28x28
            nn.BatchNorm2d(fm * 2),
            nn.ReLU(inplace=True),
            nn.Conv2d(fm * 2, 1, kernel_size=3, stride=1, padding=1),  # keep 28x28
            nn.Tanh(),  # pixels in [-1, 1]
        )

    def forward(self, z):
        z = self.fc(z)  # (B, 25088)
        z = z.view(-1, 512, 7, 7)  # (B, 512, 7, 7)
        return self.main(z)  # (B, 1, 28, 28)


class Discriminator(nn.Module):
    """image (1,28,28) -> probability that the image is real"""

    def __init__(self, fm=64):
        super().__init__()
        self.main = nn.Sequential(
            nn.Conv2d(1, fm, 4, stride=2, padding=1),  # 28x28 -> 14x14 (no BatchNorm)
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(fm, fm * 2, 4, stride=2, padding=1),  # -> 7x7
            nn.BatchNorm2d(fm * 2),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(fm * 2, fm * 4, 4, stride=2, padding=1),  # -> 4x4
            nn.BatchNorm2d(fm * 4),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Flatten(),  # (B, 256, 4, 4) -> (B, 4096)
            nn.Linear(fm * 4 * 4 * 4, 1),  # one logit: real vs. fake
            nn.Sigmoid(),  # logit -> probability [0, 1]
        )

    def forward(self, img):
        return self.main(img)


def train_gan(loader):
    print("\n=== PROJECT 2: DCGAN ===")
    netG = Generator().to(device)
    netD = Discriminator().to(device)
    optG = optim.Adam(netG.parameters(), lr=2e-4, betas=(0.5, 0.999))
    optD = optim.Adam(netD.parameters(), lr=2e-4, betas=(0.5, 0.999))
    criterion = nn.BCELoss()  # binary cross-entropy for real/fake
    real_label, fake_label = 1.0, 0.0

    for epoch in range(EPOCHS_GAN):
        for i, (real_imgs, _) in enumerate(loader):
            real_imgs = real_imgs.to(device)
            b = real_imgs.size(0)
            real_targets = torch.full((b, 1), real_label, device=device)
            fake_targets = torch.full((b, 1), fake_label, device=device)

            # ---- (A) train Discriminator: real -> 1, fake -> 0 ----
            netD.zero_grad()
            lossD_real = criterion(netD(real_imgs), real_targets)
            noise = torch.randn(b, NOISE_DIM, device=device)  # fresh random codes
            fake_imgs = netG(noise)  # generate fakes
            lossD_fake = criterion(netD(fake_imgs.detach()), fake_targets)
            # .detach(): update ONLY D here; G must not receive gradients in this step
            lossD = lossD_real + lossD_fake
            lossD.backward()
            optD.step()

            # ---- (B) train Generator: make fakes that D calls REAL ----
            netG.zero_grad()
            output = netD(fake_imgs)  # grad flows through frozen-as-judge D
            lossG = criterion(output, real_targets)  # we WANT output ~ 1
            lossG.backward()
            optG.step()

            if i % 100 == 0:
                print(
                    f"Epoch {epoch + 1}/{EPOCHS_GAN} batch {i:3d}  "
                    f"lossD={lossD.item():.3f}  lossG={lossG.item():.3f}"
                )

        with torch.no_grad():
            sample = torch.randn(16, NOISE_DIM, device=device)
            show_images(netG(sample), f"DCGAN samples after epoch {epoch + 1}")

    netG.eval()
    with torch.no_grad():
        show_images(
            netG(torch.randn(64, NOISE_DIM, device=device)),
            "Final DCGAN samples",
            ncols=8,
        )


if __name__ == "__main__":
    torch.manual_seed(42)  # reproducibility of the random bits
    loader = get_dataloader()
    train_autoencoder(loader)
    train_gan(loader)
