from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np
import random
import io

BASE_DIR = Path.home() / "android_ai_recovery"
INPUT_DIR = BASE_DIR / "dataset" / "final_150"

OUTPUT_DIRS = {
    "mild": BASE_DIR / "ai_simulation" / "swinir_lq" / "mild",
    "moderate": BASE_DIR / "ai_simulation" / "swinir_lq" / "moderate",
    "severe": BASE_DIR / "ai_simulation" / "swinir_lq" / "severe",
}

for out_dir in OUTPUT_DIRS.values():
    out_dir.mkdir(parents=True, exist_ok=True)

random.seed(42)
np.random.seed(42)

def jpeg_recompress(img: Image.Image, quality: int) -> Image.Image:
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality, optimize=True)
    buffer.seek(0)
    return Image.open(buffer).convert("RGB")

def add_gaussian_noise(img: Image.Image, sigma: float) -> Image.Image:
    arr = np.array(img).astype(np.float32)
    noise = np.random.normal(0, sigma, arr.shape)
    arr = np.clip(arr + noise, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)

def degrade_image(img: Image.Image, level: str) -> Image.Image:
    img = img.convert("RGB")

    if level == "mild":
        img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
        img = jpeg_recompress(img, quality=55)

    elif level == "moderate":
        img = img.filter(ImageFilter.GaussianBlur(radius=1.2))
        img = add_gaussian_noise(img, sigma=6)
        img = jpeg_recompress(img, quality=30)

    elif level == "severe":
        img = img.filter(ImageFilter.GaussianBlur(radius=2.0))
        img = add_gaussian_noise(img, sigma=12)
        img = jpeg_recompress(img, quality=15)

    return img

def main():
    files = sorted(INPUT_DIR.glob("*.jpg"))
    if len(files) != 150:
        raise ValueError(f"Expected 150 JPG files, found {len(files)}.")

    for level, out_dir in OUTPUT_DIRS.items():
        for file in files:
            with Image.open(file) as img:
                degraded = degrade_image(img, level)

                # Downsample for x2 super-resolution input
                lq = degraded.resize((512, 512), Image.LANCZOS)

                output_name = f"{file.stem}x2.jpg"
                lq.save(out_dir / output_name, format="JPEG", quality=90, optimize=True)

    print("SwinIR-compatible LQ sets created successfully.")

if __name__ == "__main__":
    main()
