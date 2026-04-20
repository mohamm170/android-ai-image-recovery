

from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont

BASE_DIR = Path.home() / "android_ai_recovery"

# Exact confirmed paths
ORIGINAL_PATH = BASE_DIR / "raw_real_photo_jpg" / "IMG_4654.jpg"

DEGRADED_PATHS = {
    "mild": BASE_DIR / "ai_simulation" / "degraded" / "mild" / "real_034.jpg",
    "moderate": BASE_DIR / "ai_simulation" / "degraded" / "moderate" / "real_034.jpg",
    "severe": BASE_DIR / "ai_simulation" / "degraded" / "severe" / "real_034.jpg",
}

RESTORED_PATHS = {
    "mild": BASE_DIR / "ai_simulation" / "restored" / "mild" / "real_034_SwinIR.png",
    "moderate": BASE_DIR / "ai_simulation" / "restored" / "moderate" / "real_034_SwinIR.png",
    "severe": BASE_DIR / "ai_simulation" / "restored" / "severe" / "real_034_SwinIR.png",
}

OUTPUT_DIR = BASE_DIR / "results" / "figures" / "comparison_panels"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_SIZE = (420, 420)
TOP_LABEL_HEIGHT = 48
LABEL_HEIGHT = 90
TITLE_HEIGHT = 78
PADDING = 35

BACKGROUND = "white"
TEXT_COLOR = "black"
BORDER_COLOR = "black"
SEPARATOR_COLOR = (210, 210, 210)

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

TITLE_FONT = get_font(30, bold=True)
LABEL_FONT = get_font(22, bold=False)
TOP_LABEL_FONT = get_font(22, bold=True)

def load_and_prepare(path: Path):
    img = Image.open(path).convert("RGB")
    img = ImageOps.exif_transpose(img)
    img = ImageOps.fit(img, TARGET_SIZE, Image.LANCZOS)
    return img

def draw_centered_multiline_text(draw, box, text, font, fill):
    x1, y1, x2, y2 = box
    max_width = x2 - x1 - 20

    words = text.split()
    lines = []
    current = ""

    for word in words:
        test = word if current == "" else current + " " + word
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    line_heights = []
    line_widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])

    total_text_height = sum(line_heights) + (len(lines) - 1) * 6
    y = y1 + ((y2 - y1) - total_text_height) // 2

    for line, lw, lh in zip(lines, line_widths, line_heights):
        x = x1 + ((x2 - x1) - lw) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += lh + 6

def add_label(img: Image.Image, label: str):
    canvas = Image.new("RGB", (img.width, img.height + LABEL_HEIGHT), BACKGROUND)
    canvas.paste(img, (0, 0))

    draw = ImageDraw.Draw(canvas)

    draw.rectangle(
        [0, 0, canvas.width - 1, canvas.height - 1],
        outline=BORDER_COLOR,
        width=2
    )

    label_box = (0, img.height, canvas.width, canvas.height)
    draw_centered_multiline_text(draw, label_box, label, LABEL_FONT, TEXT_COLOR)

    return canvas

def build_panel(level: str):
    original = load_and_prepare(ORIGINAL_PATH)
    degraded = load_and_prepare(DEGRADED_PATHS[level])
    restored = load_and_prepare(RESTORED_PATHS[level])

    original_l = add_label(original, "Original (Ground Truth)")
    degraded_l = add_label(degraded, f"{level.capitalize()} Degraded (Simulated Loss)")
    restored_l = add_label(restored, "AI Restoration (SwinIR Output)")

    tiles = [original_l, degraded_l, restored_l]

    if level == "mild":
        top_labels = ["(a) Original", "(b) Mild Degradation", "(c) AI Restoration"]
        title = "Mild Degradation: Visual Comparison of Image Degradation and AI-Based Restoration"
    elif level == "moderate":
        top_labels = ["(a) Original", "(b) Moderate Degradation", "(c) AI Restoration"]
        title = "Moderate Degradation: Visual Comparison of Image Degradation and AI-Based Restoration"
    else:
        top_labels = ["(a) Original", "(b) Severe Degradation", "(c) AI Restoration"]
        title = "Severe Degradation: Visual Comparison of Image Degradation and AI-Based Restoration"

    total_width = original_l.width + degraded_l.width + restored_l.width + PADDING * 4
    total_height = TITLE_HEIGHT + TOP_LABEL_HEIGHT + original_l.height + PADDING * 2

    panel = Image.new("RGB", (total_width, total_height), BACKGROUND)
    draw = ImageDraw.Draw(panel)

    title_box = (0, 0, total_width, TITLE_HEIGHT)
    draw_centered_multiline_text(draw, title_box, title, TITLE_FONT, TEXT_COLOR)

    x = PADDING
    y = TITLE_HEIGHT + TOP_LABEL_HEIGHT

    for idx, (img, top_label) in enumerate(zip(tiles, top_labels)):
        top_box = (x, TITLE_HEIGHT, x + img.width, TITLE_HEIGHT + TOP_LABEL_HEIGHT)
        draw_centered_multiline_text(draw, top_box, top_label, TOP_LABEL_FONT, TEXT_COLOR)

        panel.paste(img, (x, y))
        x += img.width + PADDING

        if idx < 2:
            sep_x = x - (PADDING // 2)
            draw.line(
                [(sep_x, TITLE_HEIGHT + 10), (sep_x, total_height - 15)],
                fill=SEPARATOR_COLOR,
                width=2
            )

    return panel

def main():
    for level in ["mild", "moderate", "severe"]:
        panel = build_panel(level)
        output_path = OUTPUT_DIR / f"final_{level}_comparison.png"
        panel.save(output_path, dpi=(300, 300))
        print(f"Saved: {output_path}")

if __name__ == "__main__":
    main()
