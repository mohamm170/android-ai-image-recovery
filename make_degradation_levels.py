from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont

BASE_DIR = Path.home() / "android_ai_recovery"

DEGRADED_PATHS = {
    "mild": BASE_DIR / "ai_simulation" / "degraded" / "mild" / "real_034.jpg",
    "moderate": BASE_DIR / "ai_simulation" / "degraded" / "moderate" / "real_034.jpg",
    "severe": BASE_DIR / "ai_simulation" / "degraded" / "severe" / "real_034.jpg",
}

OUTPUT_DIR = BASE_DIR / "results" / "figures" / "comparison_panels"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_SIZE = (420, 420)
TOP_LABEL_HEIGHT = 48
TITLE_HEIGHT = 78
PADDING = 35

BACKGROUND = "white"
TEXT_COLOR = "black"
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

def build_degradation_panel():
    mild = load_and_prepare(DEGRADED_PATHS["mild"])
    moderate = load_and_prepare(DEGRADED_PATHS["moderate"])
    severe = load_and_prepare(DEGRADED_PATHS["severe"])

    tiles = [mild, moderate, severe]
    top_labels = ["(a) Mild", "(b) Moderate", "(c) Severe"]
    title = "Controlled Degradation Levels"

    total_width = mild.width + moderate.width + severe.width + PADDING * 4
    total_height = TITLE_HEIGHT + TOP_LABEL_HEIGHT + mild.height + PADDING * 2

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
    panel = build_degradation_panel()
    output_path = OUTPUT_DIR / "figure_3_6_degradation_levels.png"
    panel.save(output_path, dpi=(300, 300))
    print(f"Saved: {output_path}")

if __name__ == "__main__":
    main()
