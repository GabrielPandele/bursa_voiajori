"""
Utilitar pentru procesare imagini la upload:
- Redimensionare la maxim 1200px lățime
- Conversie la WebP pentru performanță
- Aplicare watermark text „Bursa Voiajorilor"
"""
import io
from PIL import Image, ImageDraw, ImageFont

MAX_WIDTH = 1200
MAX_HEIGHT = 1200
WEBP_QUALITY = 82
WATERMARK_TEXT = 'bursavoiajorilor.ro'


def proceseaza_imagine(image_field):
    """
    Primește un InMemoryUploadedFile sau FieldFile,
    returnează conținutul procesat (bytes) și noul nume de fișier.
    """
    img = Image.open(image_field)

    # Convertește la RGB dacă e nevoie (RGBA, P, etc.)
    if img.mode in ('RGBA', 'P', 'LA'):
        background = Image.new('RGB', img.size, (255, 255, 255))
        if img.mode == 'P':
            img = img.convert('RGBA')
        background.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
        img = background
    elif img.mode != 'RGB':
        img = img.convert('RGB')

    # Redimensionare
    img.thumbnail((MAX_WIDTH, MAX_HEIGHT), Image.LANCZOS)

    # Watermark
    img = _aplica_watermark(img)

    # Salvare WebP
    buffer = io.BytesIO()
    img.save(buffer, format='WEBP', quality=WEBP_QUALITY, method=4)
    buffer.seek(0)

    return buffer


def _aplica_watermark(img):
    """Aplică un watermark text semi-transparent în colțul din dreapta jos."""
    draw = ImageDraw.Draw(img)

    # Dimensiune font relativ la imaginea (3% din lățime, minim 14px)
    font_size = max(14, int(img.width * 0.03))
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except (OSError, IOError):
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
        except (OSError, IOError):
            font = ImageFont.load_default()

    # Calculează dimensiune text
    bbox = draw.textbbox((0, 0), WATERMARK_TEXT, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    # Poziție: dreapta jos cu padding
    padding = int(img.width * 0.02)
    x = img.width - text_w - padding
    y = img.height - text_h - padding

    # Desenează umbra (negre) apoi textul alb semi-transparent
    shadow_offset = max(1, font_size // 20)
    draw.text((x + shadow_offset, y + shadow_offset), WATERMARK_TEXT, font=font, fill=(0, 0, 0, 80))
    draw.text((x, y), WATERMARK_TEXT, font=font, fill=(255, 255, 255, 160))

    return img
