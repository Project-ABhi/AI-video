import tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import random

try:
    from shared.utils.logger import get_logger
    logger = get_logger("thumbnail.generator")
except ImportError:
    import logging
    logger = logging.getLogger("thumbnail.generator")

# High-contrast color schemes for clickable thumbnails
COLOR_SCHEMES = [
    {"bg": (220, 20, 60), "text": (255, 255, 255), "accent": (255, 215, 0)},      # Red + White + Gold
    {"bg": (25, 25, 112), "text": (255, 255, 255), "accent": (0, 255, 127)},       # Navy + White + Green
    {"bg": (0, 0, 0), "text": (255, 255, 0), "accent": (255, 69, 0)},              # Black + Yellow + Orange
    {"bg": (75, 0, 130), "text": (255, 255, 255), "accent": (255, 165, 0)},        # Purple + White + Orange
    {"bg": (0, 100, 0), "text": (255, 255, 255), "accent": (255, 255, 0)},         # Green + White + Yellow
]


def generate_thumbnail(
    title: str,
    output_path: str = None,
    bg_image: str = None,
    variant: int = 0,
    size: tuple = (1280, 720),
) -> str:
    """Generate a clickable YouTube thumbnail."""
    if not output_path:
        output_path = tempfile.mktemp(suffix=".png")

    scheme = COLOR_SCHEMES[variant % len(COLOR_SCHEMES)]
    img = Image.new("RGB", size, scheme["bg"])
    draw = ImageDraw.Draw(img)

    # If background image provided, use it with overlay
    if bg_image and os.path.exists(bg_image):
        try:
            bg = Image.open(bg_image).resize(size)
            bg = bg.filter(ImageFilter.GaussianBlur(3))
            # Dark overlay
            overlay = Image.new("RGBA", size, (0, 0, 0, 150))
            img = bg.convert("RGBA")
            img.paste(overlay, mask=overlay)
            img = img.convert("RGB")
            draw = ImageDraw.Draw(img)
        except Exception:
            pass

    # Load font (try system fonts)
    font_size = size[0] // 12
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", font_size)
    except Exception:
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", font_size)
        except Exception:
            font = ImageFont.load_default()

    # Word wrap title
    words = title.upper().split()
    lines = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] > size[0] * 0.85:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)

    # Draw text centered with outline
    total_height = len(lines) * (font_size + 10)
    y = (size[1] - total_height) // 2

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        x = (size[0] - (bbox[2] - bbox[0])) // 2
        # Outline
        for dx in [-3, 0, 3]:
            for dy in [-3, 0, 3]:
                draw.text((x + dx, y + dy), line, fill=(0, 0, 0), font=font)
        # Main text
        draw.text((x, y), line, fill=scheme["text"], font=font)
        y += font_size + 10

    # Add accent bar at bottom
    draw.rectangle([(0, size[1] - 8), (size[0], size[1])], fill=scheme["accent"])

    img.save(output_path, quality=95)
    logger.info(f"Thumbnail generated: {output_path} (variant {variant})")
    return output_path


def generate_thumbnails(title: str, bg_image: str = None, count: int = 3) -> list[str]:
    """Generate multiple thumbnail variants."""
    paths = []
    for i in range(count):
        path = generate_thumbnail(title, variant=i, bg_image=bg_image)
        if path:
            paths.append(path)
    return paths
