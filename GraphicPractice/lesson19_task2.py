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


def main() -> None:
    btn_cancel = make_button(
        text="Отмена",
        bg=(220, 38, 38),     # красный
        size=(160, 48),
    )
    cancel_path = OUT_DIR / "btn_cancel.png"
    btn_cancel.save(cancel_path, format="PNG")
    print(f"Сохранена кнопка: {cancel_path}", flush=True)

    btn_save = make_button(
        text="Сохранить",
        bg=(16, 185, 129),    # зелёный (в единой палитре «ФитТрекера»)
        size=(160, 48),
    )
    save_path = OUT_DIR / "btn_save.png"
    btn_save.save(save_path, format="PNG")
    print(f"Сохранена кнопка: {save_path}", flush=True)


if __name__ == "__main__":
    main()