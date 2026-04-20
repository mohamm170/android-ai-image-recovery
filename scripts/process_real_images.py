from pathlib import Path
from PIL import Image, ImageOps

RAW_DIR = Path.home() / "android_ai_recovery" / "raw_real_photo_jpg"
OUTPUT_DIR = Path.home() / "android_ai_recovery" / "dataset" / "final_150"

SIZE = (1024, 1024)
JPEG_QUALITY = 90

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

VALID_EXTENSIONS = {".jpg", ".JPG", ".jpeg", ".JPEG"}

files = sorted([
    f for f in RAW_DIR.iterdir()
    if f.is_file() and f.suffix in VALID_EXTENSIONS
])

if len(files) < 50:
    raise ValueError("Not enough real images found.")

print(f"Processing {len(files)} real images...")

for idx, file in enumerate(files[:50], start=1):
    img = Image.open(file)
    img = img.convert("RGB")

    min_dim = min(img.size)
    img = ImageOps.fit(img, (min_dim, min_dim), method=Image.LANCZOS)
    img = img.resize(SIZE, Image.LANCZOS)

    output_name = f"real_{idx:03d}.jpg"

    img.save(
        OUTPUT_DIR / output_name,
        format="JPEG",
        quality=JPEG_QUALITY,
        optimize=True
    )

print("Real images processed successfully.")
