from pathlib import Path
from typing import Dict, Optional, Tuple, Union
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
BUTTONS_DIR = ASSETS_DIR / "buttons"
OUT_DIR = BASE_DIR / "output"

for directory in (ASSETS_DIR, ICONS_DIR, BUTTONS_DIR, OUT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

ColorRGB = Tuple[int, int, int]
ColorRGBA = Tuple[int, int, int, int]
ColorType = Union[ColorRGB, ColorRGBA, str]
SizeType = Tuple[int, int]
FontType = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]

# --- Задача 24.1: Палитра из 5 цветов (основной, акцентный, фон, текст, ошибка) ---
PALETTE: Dict[str, ColorRGB] = {
    "primary": (16, 185, 129),     # основной (изумрудно-зелёный)
    "accent": (14, 165, 233),      # акцентный (бирюзово-голубой)
    "background": (244, 247, 250), # фон (светлый нейтральный)
    "text": (15, 23, 42),          # текст (тёмно-графитовый)
    "error": (220, 38, 38),        # ошибка (насыщенный красный)
}

PALETTE_LABELS: Dict[str, str] = {
    "primary": "Основной",
    "accent": "Акцентный",
    "background": "Фон",
    "text": "Текст",
    "error": "Ошибка",
}

# Единые параметры геометрии для элементов интерфейса (задача 24.2)
ICON_SIZE: int = 48
ICON_STROKE: int = 3
BUTTON_SIZE: SizeType = (150, 42)
BUTTON_RADIUS: int = 10
BUTTON_FONT_SIZE: int = 18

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


def shade(color: ColorRGB, k: float) -> ColorRGB:
    """Изменяет яркость RGB-цвета на коэффициент k."""
    return tuple(max(0, min(255, int(c * k))) for c in color)  # type: ignore[return-value]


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


# --- Задача 24.2: Единый стиль иконок и кнопок ---
def make_styled_icon(
    name: str,
    color: ColorRGB = PALETTE["primary"],
    size: int = ICON_SIZE,
    stroke: int = ICON_STROKE,
) -> Image.Image:
    """Генерирует иконку единого размера и толщины штриха."""
    icon_key = name.strip().lower()
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    rgba: ColorRGBA = (color[0], color[1], color[2], 255)
    pad = max(5, round(size * 0.14))
    right = size - 1 - pad
    bottom = size - 1 - pad
    mid_x = size // 2
    mid_y = size // 2

    if icon_key == "home":
        d.line([(pad, mid_y), (mid_x, pad), (right, mid_y)], fill=rgba, width=stroke)
        wall_left = pad + 4
        wall_right = right - 4
        d.rectangle((wall_left, mid_y, wall_right, bottom), outline=rgba, width=stroke)
        door_w = 6
        door_h = 11
        d.rectangle(
            (mid_x - door_w // 2, bottom - door_h, mid_x + door_w // 2, bottom),
            fill=rgba,
        )

    elif icon_key == "settings":
        outer_r = round(size * 0.25)
        inner_r = max(3, round(size * 0.09))
        tooth_len = max(3, round(size * 0.08))
        tooth_w = max(3, round(size * 0.08))

        d.rectangle(
            (mid_x + outer_r - 1, mid_y - tooth_w // 2, mid_x + outer_r + tooth_len, mid_y + tooth_w // 2),
            fill=rgba,
        )
        d.rectangle(
            (mid_x - outer_r - tooth_len, mid_y - tooth_w // 2, mid_x - outer_r + 1, mid_y + tooth_w // 2),
            fill=rgba,
        )
        d.rectangle(
            (mid_x - tooth_w // 2, mid_y + outer_r - 1, mid_x + tooth_w // 2, mid_y + outer_r + tooth_len),
            fill=rgba,
        )
        d.rectangle(
            (mid_x - tooth_w // 2, mid_y - outer_r - tooth_len, mid_x + tooth_w // 2, mid_y - outer_r + 1),
            fill=rgba,
        )

        diag = round(size * 0.06)
        for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            x1 = mid_x + sx * round(outer_r * 0.56)
            y1 = mid_y + sy * round(outer_r * 0.56)
            d.line((x1, y1, x1 + sx * diag, y1 + sy * diag), fill=rgba, width=stroke)

        d.ellipse(
            (mid_x - outer_r, mid_y - outer_r, mid_x + outer_r, mid_y + outer_r),
            outline=rgba,
            width=stroke,
        )
        d.ellipse(
            (mid_x - inner_r, mid_y - inner_r, mid_x + inner_r, mid_y + inner_r),
            fill=rgba,
        )

    elif icon_key == "user":
        head_r = round(size * 0.15)
        head_cy = pad + head_r + 1
        d.ellipse(
            (mid_x - head_r, head_cy - head_r, mid_x + head_r, head_cy + head_r),
            outline=rgba,
            width=stroke,
        )
        d.arc(
            (pad + 2, mid_y + 1, right - 2, bottom + 7),
            start=180,
            end=360,
            fill=rgba,
            width=stroke,
        )

    elif icon_key == "search":
        lens_r = round(size * 0.21)
        lens_cx = pad + lens_r + 1
        lens_cy = pad + lens_r + 1
        d.ellipse(
            (lens_cx - lens_r, lens_cy - lens_r, lens_cx + lens_r, lens_cy + lens_r),
            outline=rgba,
            width=stroke,
        )
        offset = round(lens_r * 0.72)
        d.line((lens_cx + offset, lens_cy + offset, right, bottom), fill=rgba, width=stroke)

    elif icon_key == "exit":
        frame_right = right - 4
        d.line((pad, pad, frame_right, pad), fill=rgba, width=stroke)
        d.line((pad, pad, pad, bottom), fill=rgba, width=stroke)
        d.line((pad, bottom, frame_right, bottom), fill=rgba, width=stroke)

        arrow_start_x = mid_x - 2
        d.line((arrow_start_x, mid_y, right, mid_y), fill=rgba, width=stroke)
        step = max(4, round(size * 0.13))
        d.line((right - step, mid_y - step, right, mid_y), fill=rgba, width=stroke)
        d.line((right - step, mid_y + step, right, mid_y), fill=rgba, width=stroke)

    else:
        raise ValueError(f"Неизвестная иконка: {name}")

    return img


def make_styled_button(
    text: str,
    bg: ColorRGB,
    size: SizeType = BUTTON_SIZE,
    radius: int = BUTTON_RADIUS,
    font_size: int = BUTTON_FONT_SIZE,
    text_color: ColorRGBA = (255, 255, 255, 255),
    border_color: Optional[ColorRGB] = None,
) -> Image.Image:
    """Генерирует кнопку единого размера и радиуса скругления."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    bg_rgba: ColorRGBA = (bg[0], bg[1], bg[2], 255)
    outline_rgba: Optional[ColorRGBA] = (
        (border_color[0], border_color[1], border_color[2], 255)
        if border_color is not None
        else None
    )

    d.rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1),
        radius=radius,
        fill=bg_rgba,
        outline=outline_rgba,
        width=2 if outline_rgba else 0,
    )

    font = load_font(font_size)
    draw_centered_text(
        d,
        text=text,
        font=font,
        fill=text_color,
        center_x=size[0] // 2,
        center_y=size[1] // 2,
    )
    return img


def create_styled_logo(
    initials: str = "ФТ",
    caption: str = "ФитТрекер",
    size: int = 136,
) -> Image.Image:
    """Создаёт логотип приложения в цветах PALETTE на прозрачном фоне."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    primary = PALETTE["primary"]
    accent = PALETTE["accent"]
    text_col = PALETTE["text"]

    circle_r = round(size * 0.34)
    cx = size // 2
    cy = round(size * 0.38)

    d.ellipse(
        (cx - circle_r, cy - circle_r, cx + circle_r, cy + circle_r),
        fill=(primary[0], primary[1], primary[2], 255),
        outline=(accent[0], accent[1], accent[2], 255),
        width=3,
    )

    initials_font = load_font(round(size * 0.22))
    draw_centered_text(
        d,
        text=initials,
        font=initials_font,
        fill=(255, 255, 255, 255),
        center_x=cx,
        center_y=cy,
    )

    caption_font = load_font(round(size * 0.13))
    draw_centered_text(
        d,
        text=caption,
        font=caption_font,
        fill=(text_col[0], text_col[1], text_col[2], 255),
        center_x=cx,
        top_y=cy + circle_r + 6,
    )

    return img


def unify_assets() -> Dict[str, Image.Image]:
    """Приводит иконки и кнопки трёх состояний к палитре и единым размерам."""
    icon_names = ["home", "settings", "user", "search", "exit"]
    generated: Dict[str, Image.Image] = {}

    for idx, name in enumerate(icon_names):
        col = PALETTE["error"] if name == "exit" else (
            PALETTE["accent"] if idx % 2 == 1 else PALETTE["primary"]
        )
        icon_img = make_styled_icon(name, color=col, size=ICON_SIZE, stroke=ICON_STROKE)
        icon_img.save(ICONS_DIR / f"{name}.png", format="PNG")
        generated[f"icon_{name}"] = icon_img

    base_btn = PALETTE["primary"]
    states = {
        "btn_normal.png": ("Normal", base_btn),
        "btn_hover.png": ("Hover", shade(base_btn, 1.15)),
        "btn_pressed.png": ("Pressed", shade(base_btn, 0.85)),
    }
    for filename, (label, color_rgb) in states.items():
        btn_img = make_styled_button(
            text=label,
            bg=color_rgb,
            size=BUTTON_SIZE,
            radius=BUTTON_RADIUS,
            font_size=BUTTON_FONT_SIZE,
        )
        btn_img.save(BUTTONS_DIR / filename, format="PNG")
        generated[filename.replace(".png", "")] = btn_img

    return generated


# --- Задача 24.3: «Лист стиля» 800x500 для отчёта ---
def build_style_sheet(assets: Dict[str, Image.Image]) -> Image.Image:
    """Собирает лист стиля 800x500 с логотипом, кнопками 3 состояний, иконками и палитрой."""
    width, height = 800, 500
    bg_rgb = PALETTE["background"]
    fg_rgb = PALETTE["text"]
    primary_rgb = PALETTE["primary"]
    accent_rgb = PALETTE["accent"]

    sheet = Image.new("RGBA", (width, height), (bg_rgb[0], bg_rgb[1], bg_rgb[2], 255))
    d = ImageDraw.Draw(sheet)

    title_font = load_font(24)
    sec_font = load_font(16)
    small_font = load_font(12)

    # Шапка листа стиля
    d.rectangle((0, 0, width - 1, 54), fill=(primary_rgb[0], primary_rgb[1], primary_rgb[2], 255))
    d.text((24, 14), "ЛИСТ СТИЛЯ ИНТЕРФЕЙСА — «ФитТрекер» (800×500)", font=title_font, fill=(255, 255, 255, 255))

    # Блок 1 (слева сверху): Логотип
    d.rounded_rectangle((24, 72, 210, 246), radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
    d.text((38, 80), "Логотип", font=sec_font, fill=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 255))
    logo = create_styled_logo("ФТ", "ФитТрекер", size=136)
    sheet.paste(logo, (49, 104), logo)

    # Блок 2 (справа сверху): Палитра из 5 цветов
    d.rounded_rectangle((228, 72, 776, 246), radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
    d.text((244, 80), "Цветовая палитра (PALETTE)", font=sec_font, fill=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 255))

    swatch_keys = ["primary", "accent", "background", "text", "error"]
    swatch_w = 88
    swatch_h = 56
    gap_x = 16
    start_x = 244
    swatch_y = 114

    for idx, key in enumerate(swatch_keys):
        sx = start_x + idx * (swatch_w + gap_x)
        rgb = PALETTE[key]
        d.rounded_rectangle(
            (sx, swatch_y, sx + swatch_w, swatch_y + swatch_h),
            radius=8,
            fill=(rgb[0], rgb[1], rgb[2], 255),
            outline=(148, 163, 184, 255),
            width=1,
        )
        role_label = PALETTE_LABELS[key]
        hex_code = f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"
        draw_centered_text(d, role_label, small_font, (fg_rgb[0], fg_rgb[1], fg_rgb[2], 255), sx + swatch_w // 2, top_y=swatch_y + swatch_h + 8)
        draw_centered_text(d, hex_code, small_font, (100, 116, 139, 255), sx + swatch_w // 2, top_y=swatch_y + swatch_h + 24)

    # Блок 3 (снизу слева): Кнопки трёх состояний
    d.rounded_rectangle((24, 264, 430, 476), radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
    d.text((40, 274), "Состояния кнопок (150×42, r=10)", font=sec_font, fill=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 255))

    btn_order = [
        ("btn_normal", "Обычное"),
        ("btn_hover", "Наведение (+15%)"),
        ("btn_pressed", "Нажатие (-15%)"),
    ]
    for idx, (b_key, b_desc) in enumerate(btn_order):
        by = 304 + idx * 54
        btn_img = assets[b_key]
        sheet.paste(btn_img, (40, by), btn_img)
        d.text((206, by + 12), b_desc, font=small_font, fill=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 255))

    # Блок 4 (снизу справа): Иконки единого стиля
    d.rounded_rectangle((448, 264, 776, 476), radius=12, fill=(255, 255, 255, 255), outline=(203, 213, 225, 255), width=1)
    d.text((464, 274), "Иконки (48×48, толщина 3 px)", font=sec_font, fill=(fg_rgb[0], fg_rgb[1], fg_rgb[2], 255))

    icon_items = [
        ("home", "Домой"),
        ("settings", "Настройки"),
        ("user", "Пользователь"),
        ("search", "Поиск"),
        ("exit", "Выход"),
    ]
    for idx, (i_key, i_label) in enumerate(icon_items):
        col = idx % 3
        row = idx // 3
        ix = 466 + col * 102
        iy = 306 + row * 82
        icon_img = assets[f"icon_{i_key}"]
        sheet.paste(icon_img, (ix, iy), icon_img)
        draw_centered_text(d, i_label, small_font, (fg_rgb[0], fg_rgb[1], fg_rgb[2], 255), ix + ICON_SIZE // 2, top_y=iy + ICON_SIZE + 2)

    # Нижняя метка акцентного цвета
    d.line([(24, 486), (width - 24, 486)], fill=(accent_rgb[0], accent_rgb[1], accent_rgb[2], 255), width=3)

    return sheet.convert("RGB")


def main() -> None:
    assets = unify_assets()
    print("[24.1–24.2] Иконки и кнопки приведены к единому стилю и палитре PALETTE.", flush=True)

    style_sheet = build_style_sheet(assets)
    out_path = OUT_DIR / "style_sheet_800x500.png"
    style_sheet.save(out_path, format="PNG")
    print(f"[24.3] Лист стиля сохранён: {out_path}", flush=True)


if __name__ == "__main__":
    main()