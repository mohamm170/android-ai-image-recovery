from pathlib import Path
import csv
import math
import numpy as np
from PIL import Image

BASE_DIR = Path.home() / "android_ai_recovery"

ORIGINAL_DIR = BASE_DIR / "dataset" / "final_150"
DEGRADED_BASE = BASE_DIR / "ai_simulation" / "swinir_lq"
RESTORED_BASE = BASE_DIR / "ai_simulation" / "restored"

OUTPUT_CSV = BASE_DIR / "results" / "metrics" / "ai_metrics.csv"
OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)

TARGET_SIZE = (1024, 1024)

def load_rgb(path: Path, resize_to=None):
    img = Image.open(path).convert("RGB")
    if resize_to is not None and img.size != resize_to:
        img = img.resize(resize_to, Image.LANCZOS)
    return np.array(img).astype(np.float32)

def psnr(img1, img2):
    mse = np.mean((img1 - img2) ** 2)
    if mse == 0:
        return float("inf")
    return 20 * math.log10(255.0 / math.sqrt(mse))

def ssim_simple(img1, img2):
    img1_gray = np.mean(img1, axis=2)
    img2_gray = np.mean(img2, axis=2)

    mu1 = img1_gray.mean()
    mu2 = img2_gray.mean()
    sigma1 = img1_gray.var()
    sigma2 = img2_gray.var()
    sigma12 = ((img1_gray - mu1) * (img2_gray - mu2)).mean()

    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2

    return ((2 * mu1 * mu2 + c1) * (2 * sigma12 + c2)) / \
           ((mu1 ** 2 + mu2 ** 2 + c1) * (sigma1 + sigma2 + c2))

def usability(psnr_val, ssim_val):
    if psnr_val >= 25 and ssim_val >= 0.80:
        return "usable"
    elif psnr_val >= 18 and ssim_val >= 0.55:
        return "partial"
    else:
        return "poor"

rows = []

for level in ["mild", "moderate", "severe"]:
    degraded_dir = DEGRADED_BASE / level
    restored_dir = RESTORED_BASE / level

    for original_path in sorted(ORIGINAL_DIR.glob("*.jpg")):
        name = original_path.stem

        degraded_path = degraded_dir / f"{name}x2.jpg"
        restored_path = restored_dir / f"{name}_SwinIR.png"

        if not degraded_path.exists() or not restored_path.exists():
            continue

        original = load_rgb(original_path, resize_to=TARGET_SIZE)
        degraded = load_rgb(degraded_path, resize_to=TARGET_SIZE)
        restored = load_rgb(restored_path, resize_to=TARGET_SIZE)

        psnr_before = psnr(original, degraded)
        psnr_after = psnr(original, restored)

        ssim_before = ssim_simple(original, degraded)
        ssim_after = ssim_simple(original, restored)

        rows.append([
            name,
            level,
            round(psnr_before, 3),
            round(psnr_after, 3),
            round(ssim_before, 4),
            round(ssim_after, 4),
            usability(psnr_before, ssim_before),
            usability(psnr_after, ssim_after)
        ])

with open(OUTPUT_CSV, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "filename",
        "level",
        "psnr_before",
        "psnr_after",
        "ssim_before",
        "ssim_after",
        "usability_before",
        "usability_after"
    ])
    writer.writerows(rows)

print(f"Saved metrics to {OUTPUT_CSV}")
print(f"Total rows: {len(rows)}")
