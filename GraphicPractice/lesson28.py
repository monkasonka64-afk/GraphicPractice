from pathlib import Path
from typing import List, Tuple
import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
OUT_DIR = BASE_DIR / "output"

for directory in (ASSETS_DIR, ICONS_DIR, OUT_DIR):
    directory.mkdir(parents=True, exist_ok=True)


def get_header_image() -> Image.Image:
    """Находит логотип/баннер или создаёт запасное изображение для шапки."""
    candidates = [
        ASSETS_DIR / "logo_header.png",
        OUT_DIR / "app_logo_256.png",
        OUT_DIR / "header_gradient_800x60.png",
        OUT_DIR / "style_sheet_800x500.png",
    ]
    for path in candidates:
        if path.exists():
            img = Image.open(path).convert("RGBA")
            if img.width > 520 or img.height > 220:
                img.thumbnail((520, 220), Image.Resampling.LANCZOS)
            return img

    fallback = Image.new("RGBA", (320, 120), (16, 185, 129, 255))
    d = ImageDraw.Draw(fallback)
    d.rounded_rectangle((8, 8, 311, 111), radius=14, outline=(255, 255, 255, 255), width=2)
    d.text((78, 50), "ФитТрекер — Шапка", fill=(255, 255, 255, 255))
    return fallback


def get_thumbnails(thumb_size: Tuple[int, int] = (96, 96)) -> List[Image.Image]:
    """Возвращает 3 миниатюры заданного размера для вывода в ряд."""
    sources = [
        ICONS_DIR / "home.png",
        ICONS_DIR / "settings.png",
        ICONS_DIR / "user.png",
        OUT_DIR / "app_logo_256.png",
        OUT_DIR / "card_with_shadow.png",
    ]
    thumbnails: List[Image.Image] = []

    for path in sources:
        if len(thumbnails) == 3:
            break
        if path.exists():
            with Image.open(path) as raw:
                canvas = Image.new("RGBA", thumb_size, (255, 255, 255, 255))
                fitted = raw.convert("RGBA").copy()
                fitted.thumbnail(thumb_size, Image.Resampling.LANCZOS)
                ox = (thumb_size[0] - fitted.width) // 2
                oy = (thumb_size[1] - fitted.height) // 2
                canvas.paste(fitted, (ox, oy), fitted)
                thumbnails.append(canvas)

    palette_colors = [
        (16, 185, 129, 255),
        (14, 165, 233, 255),
        (245, 158, 11, 255),
    ]
    while len(thumbnails) < 3:
        idx = len(thumbnails)
        item = Image.new("RGBA", thumb_size, palette_colors[idx])
        thumbnails.append(item)

    return thumbnails


def main() -> None:
    root = tk.Tk()
    root.title("Практика РО 5.2 — ФитТрекер")
    root.geometry("800x600")
    root.configure(bg="#F4F7FA")

    # Задача 28.1: основное изображение через Label с сохранением ссылки
    header_pil = get_header_image()
    photo = ImageTk.PhotoImage(header_pil)

    header_label = tk.Label(root, image=photo, bg="#F4F7FA")
    header_label.image = photo  # сохраняем ссылку от сборщика мусора
    header_label.pack(pady=(24, 12))

    caption_label = tk.Label(
        root,
        text="Миниатюры разделов интерфейса «ФитТрекер»",
        font=("Arial", 13, "bold"),
        bg="#F4F7FA",
        fg="#0F172A",
    )
    caption_label.pack(pady=(8, 10))

    # Задача 28.3: 3 миниатюры в ряд через Frame и цикл
    thumbs_frame = tk.Frame(root, bg="#F4F7FA")
    thumbs_frame.pack(pady=10)

    thumb_images = get_thumbnails((96, 96))
    for pil_thumb in thumb_images:
        tk_thumb = ImageTk.PhotoImage(pil_thumb)
        tile = tk.Label(
            thumbs_frame,
            image=tk_thumb,
            bg="#FFFFFF",
            bd=1,
            relief="solid",
            padx=6,
            pady=6,
        )
        tile.image = tk_thumb  # удерживаем ссылку на каждый объект PhotoImage
        tile.pack(side="left", padx=12)

    root.mainloop()


if __name__ == "__main__":
    main()