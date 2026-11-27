from pathlib import Path
from typing import List, Optional, Tuple, Union
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
ASSETS_DIR = BASE_DIR / "assets"

OUT_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

ColorRGB = Tuple[int, int, int]
ColorRGBA = Tuple[int, int, int, int]
ColorType = Union[ColorRGB, ColorRGBA, str]
SizeType = Tuple[int, int]
FontType = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]

FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/calibri.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
]


def load_font(size: int) -> FontType:
    """Загружает системный шрифт с поддержкой кириллицы."""
    for font_path in FONT_CANDIDATES:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def lerp_color(c1: ColorRGB, c2: ColorRGB, t: float) -> ColorRGB:
    """Линейная интерполяция между двумя RGB-цветами при t в диапазоне [0.0, 1.0]."""
    t_clamped = max(0.0, min(1.0, t))
    return (
        round(c1[0] + (c2[0] - c1[0]) * t_clamped),
        round(c1[1] + (c2[1] - c1[1]) * t_clamped),
        round(c1[2] + (c2[2] - c1[2]) * t_clamped),
    )


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: FontType,
    fill: ColorType,
    center_x: int,
    center_y: Optional[int] = None,
    top_y: Optional[int] = None,
) -> None:
    """Центрирует текст через textbbox."""
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x = center_x - text_w // 2 - bbox[0]
    if top_y is not None:
        y = top_y - bbox[1]
    elif center_y is not None:
        y = center_y - text_h // 2 - bbox[1]
    else:
        y = -bbox[1]

    draw.text((x, y), text, font=font, fill=fill)


# ==================== УРОК 21: ГРАДИЕНТЫ И ТЕНИ ====================

def make_vertical_gradient(
    size: SizeType = (800, 600),
    top_color: ColorRGB = (15, 23, 82),        # тёмно-синий
    bottom_color: ColorRGB = (147, 210, 255), # светло-голубой
) -> Image.Image:
    """Задача 21.1: вертикальный градиент по строкам с использованием d.line."""
    width, height = size
    img = Image.new("RGB", (width, height), top_color)
    d = ImageDraw.Draw(img)

    denom = max(1, height - 1)
    for y in range(height):
        row_color = lerp_color(top_color, bottom_color, y / denom)
        d.line([(0, y), (width - 1, y)], fill=row_color, width=1)

    return img


def make_horizontal_gradient(
    size: SizeType = (800, 60),
    left_color: ColorRGB = (6, 78, 59),
    right_color: ColorRGB = (16, 185, 129),
    title_text: Optional[str] = "ФитТрекер — Панель активности",
) -> Image.Image:
    """Задача 21.2: горизонтальный градиент 800x60 для заголовка."""
    width, height = size
    img = Image.new("RGB", (width, height), left_color)
    d = ImageDraw.Draw(img)

    denom = max(1, width - 1)
    for x in range(width):
        col_color = lerp_color(left_color, right_color, x / denom)
        d.line([(x, 0), (x, height - 1)], fill=col_color, width=1)

    if title_text:
        font = load_font(24)
        draw_centered_text(
            d,
            text=title_text,
            font=font,
            fill=(255, 255, 255),
            center_x=width // 2,
            center_y=height // 2,
        )

    return img


def make_card_with_shadow(
    card_size: SizeType = (260, 96),
    radius: int = 16,
    card_fill: ColorRGBA = (16, 185, 129, 255),
    label: str = "Начать тренировку",
    shadow_offset: Tuple[int, int] = (4, 4),
    blur_radius: float = 6.0,
) -> Image.Image:
    """Задача 21.3: тень 40% чёрного, GaussianBlur(6) и смещение (4, 4)."""
    cw, ch = card_size
    ox, oy = shadow_offset
    pad = max(16, int(blur_radius * 3) + max(abs(ox), abs(oy)))

    canvas_w = cw + pad * 2
    canvas_h = ch + pad * 2
    canvas = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))

    shadow_alpha = round(255 * 0.40)
    shadow_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    d_shadow = ImageDraw.Draw(shadow_layer)
    sx0 = pad + ox
    sy0 = pad + oy
    d_shadow.rounded_rectangle(
        (sx0, sy0, sx0 + cw - 1, sy0 + ch - 1),
        radius=radius,
        fill=(0, 0, 0, shadow_alpha),
    )

    shadow_blurred = shadow_layer.filter(ImageFilter.GaussianBlur(blur_radius))
    canvas = Image.alpha_composite(canvas, shadow_blurred)

    card_layer = Image.new("RGBA", (canvas_w, canvas_h), (0, 0, 0, 0))
    d_card = ImageDraw.Draw(card_layer)
    cx0 = pad
    cy0 = pad
    d_card.rounded_rectangle(
        (cx0, cy0, cx0 + cw - 1, cy0 + ch - 1),
        radius=radius,
        fill=card_fill,
    )

    font = load_font(20)
    draw_centered_text(
        d_card,
        text=label,
        font=font,
        fill=(255, 255, 255, 255),
        center_x=cx0 + cw // 2,
        center_y=cy0 + ch // 2,
    )

    return Image.alpha_composite(canvas, card_layer)


# ==================== УРОК 22: ЦВЕТОКОРРЕКЦИЯ ====================

def get_source_image() -> Image.Image:
    """Ищет фото в assets/ или output/, либо создаёт тестовый фон."""
    candidates = [
        ASSETS_DIR / "photo.jpg",
        ASSETS_DIR / "photo.png",
        OUT_DIR / "bg_gradient_800x600.png",
        OUT_DIR / "banner_600x150.png",
    ]
    for path in candidates:
        if path.exists():
            return Image.open(path).convert("RGB")

    fallback = Image.new("RGB", (800, 600), (24, 110, 145))
    d = ImageDraw.Draw(fallback)
    d.ellipse((120, 90, 420, 390), fill=(16, 185, 129))
    d.rectangle((360, 220, 700, 500), fill=(245, 158, 11))
    return fallback


def apply_enhancements(
    img: Image.Image,
) -> Tuple[Image.Image, Image.Image, Image.Image]:
    """Задача 22.1: яркость (1.3), контраст (1.4) и насыщенность (0.5)."""
    bright = ImageEnhance.Brightness(img).enhance(1.3)
    contrast = ImageEnhance.Contrast(img).enhance(1.4)
    color = ImageEnhance.Color(img).enhance(0.5)
    return bright, contrast, color


def make_collage_2x2(
    tiles: List[Tuple[Image.Image, str]],
    cell_size: Tuple[int, int] = (400, 300),
    label_height: int = 36,
    gap: int = 12,
) -> Image.Image:
    """Задача 22.2: коллаж 2x2 из 4 вариантов с подписями."""
    cw, ch = cell_size
    total_w = gap * 3 + cw * 2
    total_h = gap * 3 + (ch + label_height) * 2

    collage = Image.new("RGB", (total_w, total_h), (240, 244, 248))
    d = ImageDraw.Draw(collage)
    label_font = load_font(18)

    positions = [(0, 0), (0, 1), (1, 0), (1, 1)]
    for (row, col), (tile_img, caption) in zip(positions, tiles[:4]):
        x0 = gap + col * (cw + gap)
        y0 = gap + row * (ch + label_height + gap)

        resized = tile_img.convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        collage.paste(resized, (x0, y0))
        d.rectangle((x0, y0, x0 + cw - 1, y0 + ch - 1), outline=(148, 163, 184), width=1)

        draw_centered_text(
            d,
            text=caption,
            font=label_font,
            fill=(15, 23, 42),
            center_x=x0 + cw // 2,
            top_y=y0 + ch + 6,
        )

    return collage


def darken_for_white_text(
    img: Image.Image,
    darken_factor: float = 0.40,
    headline: str = "ФитТрекер — Ежедневный прогресс",
    subline: str = "Белый текст чётко читается после затемнения фона на 40%",
) -> Image.Image:
    """Задача 22.3: затемнение фона на 40% (яркость 0.6) и белый текст."""
    darkened = ImageEnhance.Brightness(img.convert("RGB")).enhance(1.0 - darken_factor)
    d = ImageDraw.Draw(darkened)
    w, h = darkened.size

    title_font = load_font(34)
    sub_font = load_font(22)

    draw_centered_text(
        d,
        text=headline,
        font=title_font,
        fill=(255, 255, 255),
        center_x=w // 2,
        center_y=h // 2 - 24,
    )
    draw_centered_text(
        d,
        text=subline,
        font=sub_font,
        fill=(241, 245, 249),
        center_x=w // 2,
        center_y=h // 2 + 24,
    )

    return darkened


def main() -> None:
    # Урок 21
    bg_img = make_vertical_gradient((800, 600))
    bg_img.save(OUT_DIR / "bg_gradient_800x600.png", format="PNG")
    print("[21.1] Сохранено: bg_gradient_800x600.png", flush=True)

    header_img = make_horizontal_gradient((800, 60))
    header_img.save(OUT_DIR / "header_gradient_800x60.png", format="PNG")
    print("[21.2] Сохранено: header_gradient_800x60.png", flush=True)

    card_img = make_card_with_shadow()
    card_img.save(OUT_DIR / "card_with_shadow.png", format="PNG")
    print("[21.3] Сохранено: card_with_shadow.png", flush=True)

    # Урок 22
    src_img = get_source_image()
    bright_img, contrast_img, color_img = apply_enhancements(src_img)

    bright_img.save(OUT_DIR / "enhance_bright_1_3.png", format="PNG")
    contrast_img.save(OUT_DIR / "enhance_contrast_1_4.png", format="PNG")
    color_img.save(OUT_DIR / "enhance_color_0_5.png", format="PNG")
    print("[22.1] Сохранены варианты яркости, контраста и насыщенности", flush=True)

    collage = make_collage_2x2(
        [
            (src_img, "Оригинал"),
            (bright_img, "Яркость ×1.3"),
            (contrast_img, "Контраст ×1.4"),
            (color_img, "Насыщенность ×0.5"),
        ]
    )
    collage.save(OUT_DIR / "collage_2x2.png", format="PNG")
    print("[22.2] Сохранено: collage_2x2.png", flush=True)

    dark_bg = darken_for_white_text(src_img, darken_factor=0.40)
    dark_bg.save(OUT_DIR / "bg_darkened_40.png", format="PNG")
    print("[22.3] Сохранено: bg_darkened_40.png", flush=True)


if __name__ == "__main__":
    main()