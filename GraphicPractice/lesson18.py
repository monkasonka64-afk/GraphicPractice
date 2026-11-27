from pathlib import Path
from typing import Optional, Union
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
ICONS_DIR = BASE_DIR / "assets" / "icons"

OUT_DIR.mkdir(parents=True, exist_ok=True)
ICONS_DIR.mkdir(parents=True, exist_ok=True)

FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/arialbd.ttf"),
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/calibri.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
]

FontType = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]
ColorType = Union[str, tuple[int, int, int], tuple[int, int, int, int]]


def load_font(size: int) -> FontType:
    """Загружает системный шрифт с поддержкой кириллицы."""
    for font_path in FONT_CANDIDATES:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: FontType,
    fill: ColorType,
    center_x: int,
    center_y: Optional[int] = None,
    top_y: Optional[int] = None,
) -> None:
    """Рисует текст точно по центру по X (и по центру по Y или от top_y)."""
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


# --- Задача 18.1: Логотип 256x256 с прозрачным фоном ---
def create_app_logo(
    dst: Path,
    initials: str = "ФТ",
    caption: str = "ФитТрекер",
    circle_color: ColorType = (16, 185, 129, 255),
    accent_color: ColorType = (167, 243, 208, 255),
) -> Path:
    """Создаёт логотип 256x256: цветной круг, инициалы по центру и подпись снизу."""
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Цветной круг в верхней части холста
    circle_box = (48, 18, 208, 178)
    d.ellipse(circle_box, fill=circle_color, outline=accent_color, width=5)

    # Инициалы по центру круга
    initials_font = load_font(56)
    draw_centered_text(
        d,
        text=initials,
        font=initials_font,
        fill=(255, 255, 255, 255),
        center_x=128,
        center_y=98,
    )

    # Подпись под кругом
    caption_font = load_font(26)
    draw_centered_text(
        d,
        text=caption,
        font=caption_font,
        fill=(6, 78, 59, 255),
        center_x=128,
        top_y=194,
    )

    img.save(dst, format="PNG")
    return dst


# --- Задача 18.3: Универсальная функция создания иконок единого стиля ---
def make_icon(
    name: str,
    color: ColorType = (16, 185, 129, 255),
    size: int = 48,
) -> Image.Image:
    """
    Генерирует иконку единого стиля с использованием только ImageDraw.
    Поддерживаемые имена: home, settings, user, search, exit.
    """
    icon_key = name.strip().lower()
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    stroke = max(2, round(size * 0.07))
    pad = max(4, round(size * 0.14))
    right = size - 1 - pad
    bottom = size - 1 - pad
    mid_x = size // 2
    mid_y = size // 2

    if icon_key == "home":
        roof_top = (mid_x, pad)
        roof_left = (pad, mid_y)
        roof_right = (right, mid_y)
        d.line([roof_left, roof_top, roof_right], fill=color, width=stroke)

        wall_left = pad + max(3, round(size * 0.08))
        wall_right = right - max(3, round(size * 0.08))
        wall_top = mid_y
        d.rectangle((wall_left, wall_top, wall_right, bottom), outline=color, width=stroke)

        door_w = max(4, round(size * 0.14))
        door_h = max(6, round(size * 0.24))
        d.rectangle(
            (mid_x - door_w // 2, bottom - door_h, mid_x + door_w // 2, bottom),
            fill=color,
        )

    elif icon_key == "settings":
        outer_r = round(size * 0.27)
        inner_r = max(2, round(size * 0.10))
        tooth_len = max(3, round(size * 0.09))
        tooth_w = max(2, round(size * 0.08))

        for angle_deg in (0, 60, 120, 180, 240, 300):
            if angle_deg == 0:
                d.rectangle(
                    (mid_x + outer_r - 1, mid_y - tooth_w // 2, mid_x + outer_r + tooth_len, mid_y + tooth_w // 2),
                    fill=color,
                )
            elif angle_deg == 180:
                d.rectangle(
                    (mid_x - outer_r - tooth_len, mid_y - tooth_w // 2, mid_x - outer_r + 1, mid_y + tooth_w // 2),
                    fill=color,
                )
            elif angle_deg == 90:
                d.rectangle(
                    (mid_x - tooth_w // 2, mid_y + outer_r - 1, mid_x + tooth_w // 2, mid_y + outer_r + tooth_len),
                    fill=color,
                )
            elif angle_deg == 270:
                d.rectangle(
                    (mid_x - tooth_w // 2, mid_y - outer_r - tooth_len, mid_x + tooth_w // 2, mid_y - outer_r + 1),
                    fill=color,
                )
            else:
                diag = round(size * 0.06)
                sign_x = 1 if angle_deg in (60, 300) else -1
                sign_y = 1 if angle_deg in (60, 120) else -1
                x1 = mid_x + sign_x * round(outer_r * 0.55)
                y1 = mid_y + sign_y * round(outer_r * 0.55)
                x2 = x1 + sign_x * diag
                y2 = y1 + sign_y * diag
                d.line((x1, y1, x2, y2), fill=color, width=stroke)

        d.ellipse(
            (mid_x - outer_r, mid_y - outer_r, mid_x + outer_r, mid_y + outer_r),
            outline=color,
            width=stroke,
        )
        d.ellipse(
            (mid_x - inner_r, mid_y - inner_r, mid_x + inner_r, mid_y + inner_r),
            fill=color,
        )

    elif icon_key == "user":
        head_r = round(size * 0.16)
        head_cy = pad + head_r + max(1, round(size * 0.02))
        d.ellipse(
            (mid_x - head_r, head_cy - head_r, mid_x + head_r, head_cy + head_r),
            outline=color,
            width=stroke,
        )

        shoulders_box = (
            pad + max(1, round(size * 0.04)),
            mid_y + max(1, round(size * 0.02)),
            right - max(1, round(size * 0.04)),
            bottom + round(size * 0.16),
        )
        d.arc(shoulders_box, start=180, end=360, fill=color, width=stroke)

    elif icon_key == "search":
        lens_r = round(size * 0.22)
        lens_cx = pad + lens_r + max(1, round(size * 0.02))
        lens_cy = pad + lens_r + max(1, round(size * 0.02))
        d.ellipse(
            (lens_cx - lens_r, lens_cy - lens_r, lens_cx + lens_r, lens_cy + lens_r),
            outline=color,
            width=stroke,
        )

        offset = round(lens_r * 0.72)
        handle_start = (lens_cx + offset, lens_cy + offset)
        handle_end = (right, bottom)
        d.line((handle_start, handle_end), fill=color, width=stroke + 1)

    elif icon_key == "exit":
        frame_right = right - max(3, round(size * 0.10))
        d.line((pad, pad, frame_right, pad), fill=color, width=stroke)
        d.line((pad, pad, pad, bottom), fill=color, width=stroke)
        d.line((pad, bottom, frame_right, bottom), fill=color, width=stroke)

        arrow_start_x = mid_x - max(2, round(size * 0.05))
        arrow_tip_x = right
        d.line((arrow_start_x, mid_y, arrow_tip_x, mid_y), fill=color, width=stroke)

        head_step = max(4, round(size * 0.14))
        d.line(
            (arrow_tip_x - head_step, mid_y - head_step, arrow_tip_x, mid_y),
            fill=color,
            width=stroke,
        )
        d.line(
            (arrow_tip_x - head_step, mid_y + head_step, arrow_tip_x, mid_y),
            fill=color,
            width=stroke,
        )

    else:
        raise ValueError(
            f"Неизвестное имя иконки '{name}'. Доступно: home, settings, user, search, exit."
        )

    return img


def main() -> None:
    # 18.1: Логотип «ФитТрекер» 256x256 с прозрачным фоном
    logo_path = OUT_DIR / "app_logo_256.png"
    create_app_logo(
        logo_path,
        initials="ФТ",
        caption="ФитТрекер",
        circle_color=(16, 185, 129, 255),
        accent_color=(167, 243, 208, 255),
    )
    print(f"[18.1] Логотип сохранён: {logo_path}", flush=True)

    # 18.2: Набор из 5 иконок 48x48 в assets/icons
    icon_specs = [
        ("home", "home.png", (16, 185, 129, 255)),
        ("settings", "settings.png", (55, 65, 81, 255)),
        ("user", "user.png", (14, 116, 144, 255)),
        ("search", "search.png", (217, 119, 6, 255)),
        ("exit", "exit.png", (185, 28, 28, 255)),
    ]

    for icon_name, filename, icon_color in icon_specs:
        icon_img = make_icon(icon_name, color=icon_color, size=48)
        out_path = ICONS_DIR / filename
        icon_img.save(out_path, format="PNG")
        print(f"[18.2] Иконка сохранена: {out_path}", flush=True)


if __name__ == "__main__":
    main()