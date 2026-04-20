from pathlib import Path
import math
import random

from PIL import Image, ImageDraw

OUTPUT_DIR = Path.home() / "android_ai_recovery" / "dataset" / "final_150"
SIZE = (1024, 1024)
JPEG_QUALITY = 90

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_jpeg(img: Image.Image, filename: str) -> None:
    img = img.convert("RGB")
    img.save(OUTPUT_DIR / filename, format="JPEG", quality=JPEG_QUALITY, optimize=True)


def clamp(value: float) -> int:
    return max(0, min(255, int(round(value))))


def generate_gradients():
    width, height = SIZE

    for i in range(50):
        img = Image.new("RGB", SIZE)
        pixels = img.load()

        mode = i % 10

        for y in range(height):
            for x in range(width):
                xn = x / (width - 1)
                yn = y / (height - 1)

                if mode == 0:
                    v = clamp(255 * xn)
                    color = (v, v, v)

                elif mode == 1:
                    v = clamp(255 * yn)
                    color = (v, v, v)

                elif mode == 2:
                    v = clamp(255 * ((xn + yn) / 2))
                    color = (v, v, v)

                elif mode == 3:
                    cx, cy = 0.5, 0.5
                    d = math.sqrt((xn - cx) ** 2 + (yn - cy) ** 2)
                    v = clamp(255 * (1 - min(d / 0.707, 1)))
                    color = (v, v, v)

                elif mode == 4:
                    r = clamp(255 * xn)
                    g = clamp(255 * yn)
                    b = clamp(255 * (1 - xn))
                    color = (r, g, b)

                elif mode == 5:
                    v = clamp(255 * abs(math.sin(xn * math.pi)))
                    color = (v, v, clamp(255 * yn))

                elif mode == 6:
                    v = clamp(255 * abs(math.cos(yn * math.pi)))
                    color = (clamp(255 * xn), v, v)

                elif mode == 7:
                    r = clamp(255 * ((xn + yn) / 2))
                    g = clamp(255 * abs(xn - yn))
                    b = clamp(255 * (1 - yn))
                    color = (r, g, b)

                elif mode == 8:
                    bands = 16
                    v = clamp(255 * (int(xn * bands) / (bands - 1)))
                    color = (v, clamp(255 * yn), 255 - v)

                else:
                    cx, cy = 0.5, 0.5
                    angle = math.atan2(yn - cy, xn - cx)
                    norm = (angle + math.pi) / (2 * math.pi)
                    v = clamp(255 * norm)
                    color = (v, 255 - v, clamp(255 * xn))

                pixels[x, y] = color

        save_jpeg(img, f"grad_{i+1:03d}.jpg")


def random_color():
    return tuple(random.randint(0, 255) for _ in range(3))


def generate_shapes():
    width, height = SIZE
    random.seed(42)

    for i in range(50):
        img = Image.new("RGB", SIZE, color=(255, 255, 255))
        draw = ImageDraw.Draw(img)

        mode = i % 10

        if mode == 0:
            for y in range(0, height, 32):
                draw.line((0, y, width, y), fill=random_color(), width=4)
            for x in range(0, width, 32):
                draw.line((x, 0, x, height), fill=random_color(), width=4)

        elif mode == 1:
            for _ in range(80):
                x1 = random.randint(0, width - 200)
                y1 = random.randint(0, height - 200)
                x2 = x1 + random.randint(40, 260)
                y2 = y1 + random.randint(40, 260)
                draw.rectangle((x1, y1, x2, y2), outline=random_color(), width=5)

        elif mode == 2:
            for _ in range(70):
                x1 = random.randint(0, width - 200)
                y1 = random.randint(0, height - 200)
                x2 = x1 + random.randint(30, 220)
                y2 = y1 + random.randint(30, 220)
                draw.ellipse((x1, y1, x2, y2), outline=random_color(), width=5)

        elif mode == 3:
            for _ in range(120):
                x1 = random.randint(0, width)
                y1 = random.randint(0, height)
                x2 = random.randint(0, width)
                y2 = random.randint(0, height)
                draw.line((x1, y1, x2, y2), fill=random_color(), width=random.randint(2, 6))

        elif mode == 4:
            for _ in range(40):
                points = [
                    (random.randint(0, width), random.randint(0, height))
                    for _ in range(random.randint(3, 6))
                ]
                draw.polygon(points, outline=random_color(), width=4)

        elif mode == 5:
            block = 64
            for y in range(0, height, block):
                for x in range(0, width, block):
                    draw.rectangle((x, y, x + block, y + block), outline=(0, 0, 0), width=2)
                    if (x // block + y // block) % 2 == 0:
                        draw.rectangle((x, y, x + block, y + block), fill=random_color())

        elif mode == 6:
            for r in range(40, 500, 35):
                draw.ellipse(
                    (width // 2 - r, height // 2 - r, width // 2 + r, height // 2 + r),
                    outline=random_color(),
                    width=4,
                )

        elif mode == 7:
            for offset in range(-height, width, 40):
                draw.line((offset, 0, offset + height, height), fill=random_color(), width=5)

        elif mode == 8:
            for _ in range(90):
                x = random.randint(50, width - 50)
                y = random.randint(50, height - 50)
                size = random.randint(20, 120)
                draw.rectangle((x - size, y - size, x + size, y + size), outline=random_color(), width=3)
                draw.ellipse((x - size, y - size, x + size, y + size), outline=random_color(), width=3)

        else:
            for y in range(0, height, 80):
                for x in range(0, width, 80):
                    cx = x + 40
                    cy = y + 40
                    draw.line((cx - 30, cy, cx + 30, cy), fill=random_color(), width=4)
                    draw.line((cx, cy - 30, cx, cy + 30), fill=random_color(), width=4)
                    draw.rectangle((cx - 20, cy - 20, cx + 20, cy + 20), outline=random_color(), width=3)

        save_jpeg(img, f"shape_{i+1:03d}.jpg")


if __name__ == "__main__":
    generate_gradients()
    generate_shapes()
    print("Done. Generated 50 gradient images and 50 shape images.")
