from pathlib import Path
from typing import Optional, Tuple, Union
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "assets" / "buttons"
OUT_DIR.mkdir(parents=True, exist_ok=True)

ColorRGB = Tuple[int, int, int]
ColorRGBA = Tuple[int, int, int, int]
ColorType = Union[ColorRGB, ColorRGBA, str]
SizeType = Tuple[int, int]
FontType = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]

FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/calibri.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
]


def load_font(size: int = 20) -> FontType:
    """Загружает системный шрифт с поддержкой кириллицы."""
    for font_path in FONT_CANDIDATES:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size)
    return ImageFont.load_default()


def shade(color: ColorRGB, k: float) -> ColorRGB:
    """Изменяет яркость RGB-цвета на коэффициент k (например, 1.15 или 0.85)."""
    return tuple(max(0, min(255, int(c * k))) for c in color)  # type: ignore[return-value]


def make_button(
    text: str,
    bg: ColorRGB,
    size: SizeType = (160, 48),
    radius: int = 10,
    font_size: int = 20,
    text_color: ColorType = (255, 255, 255, 255),
    outline: Optional[ColorType] = None,
) -> Image.Image:
    """Рисует кнопку заданного размера с прозрачными углами и текстом по центру."""
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    bg_rgba: ColorRGBA = (bg[0], bg[1], bg[2], 255)
    d.rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1),
        radius=radius,
        fill=bg_rgba,
        outline=outline,
        width=2 if outline else 0,
    )

    font = load_font(font_size)
    box = d.textbbox((0, 0), text, font=font)
    text_w = box[2] - box[0]
    text_h = box[3] - box[1]

    x = (size[0] - text_w) // 2 - box[0]
    y = (size[1] - text_h) // 2 - box[1]

    d.text((x, y), text, font=font, fill=text_color)
    return img


def generate_button_states(
    label: str = "Старт",
    base_color: ColorRGB = (16, 185, 129),
    size: SizeType = (160, 48),
    out_dir: Path = OUT_DIR,
) -> None:
    """Генерирует три файла состояний кнопки: обычное, наведение (+15%), нажатие (-15%)."""
    hover_color = shade(base_color, 1.15)
    pressed_color = shade(base_color, 0.85)

    states = {
        "btn_normal.png": (base_color, "Обычное (основной цвет)"),
        "btn_hover.png": (hover_color, "Наведение (светлее на 15%)"),
        "btn_pressed.png": (pressed_color, "Нажатие (темнее на 15%)"),
    }

    for filename, (color_rgb, description) in states.items():
        btn_img = make_button(text=label, bg=color_rgb, size=size)
        dst = out_dir / filename
        btn_img.save(dst, format="PNG")
        print(f"[{description}] Сохранено: {dst} | RGB={color_rgb}", flush=True)


def main() -> None:
    generate_button_states(
        label="Тренировка",
        base_color=(16, 185, 129),
        size=(160, 48),
    )


if __name__ == "__main__":
    main()