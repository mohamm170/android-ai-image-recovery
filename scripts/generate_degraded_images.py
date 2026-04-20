from PIL import Image, ImageFilter
import numpy as np
import random
import io

# Ensure reproducibility
random.seed(42)
np.random.seed(42)

def jpeg_recompress(img, quality):
    """Apply JPEG compression to simulate compression artefacts."""
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")

def add_gaussian_noise(img, sigma):
    """Add Gaussian noise to simulate sensor or transmission noise."""
    arr = np.array(img).astype(np.float32)
    noise = np.random.normal(0, sigma, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def degrade_image(img, level):
    """Apply controlled degradation at different severity levels."""
    img = img.convert("RGB")

    if level == "mild":
        # slight resolution loss and mild blur
        img = img.resize((768, 768)).resize((1024, 1024))
        img = img.filter(ImageFilter.GaussianBlur(radius=0.8))
        img = jpeg_recompress(img, quality=45)

    elif level == "moderate":
        # Increased blur, noise, and compression
        img = img.resize((512, 512)).resize((1024, 1024))
        img = img.filter(ImageFilter.GaussianBlur(radius=1.5))
        img = add_gaussian_noise(img, sigma=8)
        img = jpeg_recompress(img, quality=25)

    elif level == "severe":
        # heavy degradation with structural corruption
        img = img.resize((256, 256)).resize((1024, 1024))
        img = img.filter(ImageFilter.GaussianBlur(radius=2.5))
        img = add_gaussian_noise(img, sigma=15)
        img = jpeg_recompress(img, quality=12)

        # introduce block-level corruption
        arr = np.array(img)
        h, w, _ = arr.shape
        for _ in range(6):
            x = random.randint(0, w - 128)
            y = random.randint(0, h - 128)
            bw = random.randint(48, 128)
            bh = random.randint(48, 128)
            arr[y:y+bh, x:x+bw] = random.randint(0, 255)
        img = Image.fromarray(arr)

    return img