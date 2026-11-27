from pathlib import Path
from PIL import Image, ImageDraw

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "output"
OUT_DIR.mkdir(exist_ok=True)


# --- Задача 16.1: Холст 300x300 с прямоугольником, эллипсом, линией и многоугольником ---
def draw_shapes(dst: Path) -> None:
    img = Image.new("RGBA", (300, 300), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    d.rectangle((20, 20, 140, 140), fill=(52, 152, 219), outline="black", width=3)
    d.ellipse((160, 20, 280, 140), fill=(231, 76, 60))
    d.line((20, 200, 280, 280), fill="green", width=5)
    d.polygon([(150, 160), (200, 250), (100, 250)], fill=(241, 196, 15))

    img.save(dst, format="PNG")


# --- Задача 16.2: Иконка «Домой» 64x64 с прозрачным фоном ---
def draw_home_icon(dst: Path) -> None:
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    # Крыша (треугольник)
    d.polygon([(32, 10), (8, 32), (56, 32)], fill=(231, 76, 60), outline=(44, 62, 80))
    # Основание дома (квадрат / прямоугольник)
    d.rectangle((16, 32, 48, 56), fill=(52, 152, 219), outline=(44, 62, 80), width=2)
    # Дверь по центру
    d.rectangle((28, 41, 36, 56), fill=(241, 196, 15), outline=(44, 62, 80), width=1)

    img.save(dst, format="PNG")


# --- Задача 16.3: Иконки «Закрыть» (крестик) и «Плюс» размером 24x24 ---
def draw_close_icon(dst: Path) -> None:
    img = Image.new("RGBA", (24, 24), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    color = (231, 76, 60, 255)
    d.line((5, 5, 19, 19), fill=color, width=3)
    d.line((19, 5, 5, 19), fill=color, width=3)

    img.save(dst, format="PNG")


def draw_plus_icon(dst: Path) -> None:
    img = Image.new("RGBA", (24, 24), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    color = (46, 204, 113, 255)
    d.line((12, 4, 12, 20), fill=color, width=3)
    d.line((4, 12, 20, 12), fill=color, width=3)

    img.save(dst, format="PNG")


draw_shapes(OUT_DIR / "shapes.png")
draw_home_icon(OUT_DIR / "icon_home.png")
draw_close_icon(OUT_DIR / "icon_close.png")
draw_plus_icon(OUT_DIR / "icon_plus.png")

print("Готово! Файлы сохранены в:", OUT_DIR)