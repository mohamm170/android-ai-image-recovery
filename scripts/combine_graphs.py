

from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont

BASE_DIR = Path.home() / "android_ai_recovery"
FIG_DIR = BASE_DIR / "results" / "figures"
OUT_DIR = FIG_DIR / "combined"
OUT_DIR.mkdir(parents=True, exist_ok=True)

GRAPH_PATHS = [
    FIG_DIR / "figure_psnr_before_after_refined.png",
    FIG_DIR / "figure_ssim_before_after_refined.png",
    FIG_DIR / "figure_usability_after_ai_refined.png",
]

OUTPUT_PATH = OUT_DIR / "combined_ai_results_figure.png"

BACKGROUND = "white"
PADDING = 35
TITLE_HEIGHT = 90
BORDER_COLOR = (180, 180, 180)
SEPARATOR_COLOR = (210, 210, 210)

TARGET_WIDTH = 700

def get_font(size=20, bold=False):
    candidates = []
    if bold:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Helvetica Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
        ]
    else:
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Helvetica.ttf",
        ]

    for font_path in candidates:
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            continue
    return ImageFont.load_default()

TITLE_FONT = get_font(28, bold=True)

def draw_centered_text(draw, box, text, font, fill="black"):
    x1, y1, x2, y2 = box
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = x1 + ((x2 - x1) - text_w) // 2
    y = y1 + ((y2 - y1) - text_h) // 2
    draw.text((x, y), text, font=font, fill=fill)

def resize_keep_aspect(img: Image.Image, target_width: int) -> Image.Image:
    w, h = img.size
    new_height = int(h * (target_width / w))
    return img.resize((target_width, new_height), Image.LANCZOS)

def main():
    images = []
    for path in GRAPH_PATHS:
        if not path.exists():
            raise FileNotFoundError(f"Missing graph file: {path}")
        img = Image.open(path).convert("RGB")
        img = ImageOps.exif_transpose(img)
        img = resize_keep_aspect(img, TARGET_WIDTH)
        images.append(img)

    max_height = max(img.height for img in images)
    total_width = sum(img.width for img in images) + PADDING * 4
    total_height = max_height + TITLE_HEIGHT + PADDING * 2

    canvas = Image.new("RGB", (total_width, total_height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)

    title = "Quantitative Evaluation of AI-Based Image Enhancement Across Degradation Levels"
    draw_centered_text(draw, (0, 0, total_width, TITLE_HEIGHT), title, TITLE_FONT)

    x = PADDING
    y = TITLE_HEIGHT + PADDING // 2

    for i, img in enumerate(images):
        canvas.paste(img, (x, y))

        draw.rectangle(
            [x, y, x + img.width - 1, y + img.height - 1],
            outline=BORDER_COLOR,
            width=1
        )

        x += img.width + PADDING

        if i < len(images) - 1:
            sep_x = x - (PADDING // 2)
            draw.line(
                [(sep_x, TITLE_HEIGHT + 10), (sep_x, total_height - 15)],
                fill=SEPARATOR_COLOR,
                width=2
            )

    canvas.save(OUTPUT_PATH, dpi=(300, 300))
    print(f"Saved combined figure to: {OUTPUT_PATH}")

if __name__ == "__main__":
    main()
