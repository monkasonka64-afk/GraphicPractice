from pathlib import Path
from typing import Optional, Union
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Шрифты в Windows с поддержкой кириллицы и казахских букв (ә, ң, ү, қ)
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/arial.ttf"),
    Path("C:/Windows/Fonts/calibri.ttf"),
    Path("C:/Windows/Fonts/segoeui.ttf"),
    Path("C:/Windows/Fonts/tahoma.ttf"),
    Path("C:/Windows/Fonts/times.ttf"),
]

FontType = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]


def load_font(size: int) -> tuple[FontType, str]:
    """Загружает первый найденный шрифт из Windows."""
    for font_path in FONT_CANDIDATES:
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size=size), str(font_path)
    return ImageFont.load_default(), "DEFAULT"


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    canvas_size: tuple[int, int],
    text: str,
    font: FontType,
    fill=(20, 20, 20),
    y_override: Optional[int] = None,
) -> tuple[int, int]:
    """Центрирует текст по горизонтали (и по вертикали, если y_override не задан) через textbbox."""
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    x = (canvas_size[0] - text_width) // 2 - bbox[0]
    y = (
        (canvas_size[1] - text_height) // 2 - bbox[1]
        if y_override is None
        else y_override - bbox[1]
    )

    draw.text((x, y), text, font=font, fill=fill)
    return x, y


def main() -> None:
    # --- Задача 17.1: Надпись системным шрифтом Windows ---
    font_32, used_font_32 = load_font(32)
    img_17_1 = Image.new("RGB", (400, 140), (245, 247, 250))
    d_17_1 = ImageDraw.Draw(img_17_1)
    d_17_1.text((20, 20), "Привет", font=font_32, fill="black")

    out_17_1 = OUT_DIR / "task17_1_hello.png"
    img_17_1.save(out_17_1, format="PNG")
    print(f"[17.1] Сохранено: {out_17_1.name} (шрифт: {used_font_32})", flush=True)

    # --- Задача 17.2: Центрирование текста через textbbox ---
    centered_text = "ГрафМастер UI — Центрирование"
    img_17_2 = Image.new("RGB", (520, 160), (255, 255, 255))
    d_17_2 = ImageDraw.Draw(img_17_2)
    cx, cy = draw_centered_text(
        d_17_2,
        img_17_2.size,
        centered_text,
        font_32,
        fill=(30, 58, 138),
    )

    out_17_2 = OUT_DIR / "task17_2_centered.png"
    img_17_2.save(out_17_2, format="PNG")
    print(f"[17.2] Сохранено: {out_17_2.name}, координаты=({cx}, {cy})", flush=True)

    # --- Задача 17.3: Баннер 600x150 на кириллице и казахском языке (ә, ң, ү, қ) ---
    font_title, used_font_title = load_font(34)
    font_kz, used_font_kz = load_font(26)

    banner = Image.new("RGB", (600, 150), (24, 39, 75))
    d_banner = ImageDraw.Draw(banner)
    d_banner.rectangle((8, 8, 591, 141), outline=(96, 165, 250), width=2)

    ru_title = "ГрафМастер UI"
    kz_subtitle = "Әлем — Өңдеу — Құрал — Ңұсқа"

    draw_centered_text(
        d_banner,
        banner.size,
        ru_title,
        font_title,
        fill=(255, 255, 255),
        y_override=26,
    )
    draw_centered_text(
        d_banner,
        banner.size,
        kz_subtitle,
        font_kz,
        fill=(250, 204, 21),
        y_override=82,
    )

    out_17_3 = OUT_DIR / "banner_600x150.png"
    banner.save(out_17_3, format="PNG")
    print(f"[17.3] Сохранено: {out_17_3.name} (шрифт: {used_font_kz})", flush=True)

    print(f"\nВсе файлы сохранены в: {OUT_DIR}", flush=True)


if __name__ == "__main__":
    main()