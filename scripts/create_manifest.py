from pathlib import Path
import hashlib
import csv
from PIL import Image

DATASET_DIR = Path.home() / "android_ai_recovery" / "dataset" / "final_150"
MANIFEST_DIR = Path.home() / "android_ai_recovery" / "dataset" / "manifest"
MANIFEST_PATH = MANIFEST_DIR / "final_150_manifest.csv"

MANIFEST_DIR.mkdir(parents=True, exist_ok=True)

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def category_from_name(filename: str) -> str:
    if filename.startswith("grad_"):
        return "gradient"
    if filename.startswith("shape_"):
        return "shape"
    if filename.startswith("real_"):
        return "real"
    return "unknown"

files = sorted(DATASET_DIR.glob("*.jpg"))

if len(files) != 150:
    raise ValueError(f"Expected 150 JPG files, found {len(files)}.")

with open(MANIFEST_PATH, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["filename", "category", "width", "height", "file_size_bytes", "sha256"])

    for file in files:
        with Image.open(file) as img:
            width, height = img.size

        writer.writerow([
            file.name,
            category_from_name(file.name),
            width,
            height,
            file.stat().st_size,
            sha256_file(file)
        ])

print(f"Manifest created successfully: {MANIFEST_PATH}")
